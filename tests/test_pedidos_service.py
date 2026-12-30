from app.models.cliente import Cliente
from app.models.pedido import Pedido
from app.models.producto import Producto
from app.models.restaurante import Restaurante
from app.models.detalle_pedido import DetallePedido
from app.schemas.pedido import DetallePedidoCreate, PedidoCreate, DetallePedidoUpdate
from app.models.historial_pedido import HistorialPedido
from app.services.cliente_service import asociar_cliente_restaurante
from app.services.pedido_service import (
    agregar_detalle,
    crear_pedido,
    actualizar_cantidad_detalle,
    eliminar_detalle,
    validar_transicion_estado,
    cambiar_estado_pedido,
    solicitar_cancelacion_pedido,
    TRANSICIONES_PEDIDO,
    cancelar_pedido_pendiente,
    resolver_solicitud_cancelacion_pedido,
)
from tests.conftest import db



def test_crear_pedido_desde_servicio(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.commit()

    datos = PedidoCreate(
        cliente_id=cliente.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456"
    )

    pedido = crear_pedido(
        db,
        datos,
        restaurante_id=1
    )

    assert pedido is not None
    assert pedido.cliente_id == cliente.id
    assert pedido.restaurante_id == 1
    assert pedido.total == 0
    assert pedido.estado == "pendiente"

    historial = db.query(HistorialPedido).filter(
        HistorialPedido.pedido_id == pedido.id
    ).all()

    assert len(historial) == 1
    assert historial[0].estado_anterior is None
    assert historial[0].estado_nuevo == "pendiente"




def test_crear_pedido_rechaza_cliente_no_asociado(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.flush()

    datos = PedidoCreate(
        cliente_id=cliente.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456"
    )

    pedido = crear_pedido(
        db,
        datos,
        restaurante_id=1
    )

    assert pedido is None


def test_agregar_detalle_actualiza_subtotal_y_total(db):

    # Arrange: crear cliente y asociarlo al restaurante
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    # Crear producto
    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    # Crear pedido
    datos_pedido = PedidoCreate(
        cliente_id=cliente.id,
        tipo_entrega="delivery",
        direccion_entrega="Córdoba 123"
    )

    pedido = crear_pedido(db, datos_pedido, 1)

    # Act: agregar el producto al pedido
    datos_detalle = DetallePedidoCreate(
        producto_id=producto.id,
        cantidad=2
    )

    detalle = agregar_detalle(
        db,
        pedido.id,
        datos_detalle,
        1
    )

    # Assert: verificar los cálculos
    assert detalle is not None
    assert detalle.nombre_producto == "Hamburguesa"
    assert detalle.cantidad == 2
    assert detalle.precio_unitario == 5000
    assert detalle.subtotal == 10000

    assert pedido.total == 10000


def test_agregar_mismo_producto_acumula_cantidad(db):
    # Arrange: preparar cliente
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    # Crear producto
    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    # Crear pedido
    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    # Act: agregar el mismo producto dos veces
    primer_detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=2
        ),
        1
    )

    segundo_detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=3
        ),
        1
    )

    # Assert: verificar acumulación
    detalles = db.query(DetallePedido).filter(
        DetallePedido.pedido_id == pedido.id
    ).all()

    assert primer_detalle.id == segundo_detalle.id
    assert len(detalles) == 1

    assert segundo_detalle.cantidad == 5
    assert segundo_detalle.precio_unitario == 5000
    assert segundo_detalle.subtotal == 25000

    assert pedido.total == 25000


def test_agregar_productos_diferentes_actualiza_total(db):
    # Arrange: crear cliente
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    # Crear productos
    hamburguesa = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    gaseosa = Producto(
        restaurante_id=1,
        nombre="Gaseosa",
        descripcion="Gaseosa 500ml",
        precio=2000,
        disponible=True
    )

    db.add_all([hamburguesa, gaseosa])
    db.commit()
    db.refresh(hamburguesa)
    db.refresh(gaseosa)

    # Crear pedido
    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    # Act: agregar ambos productos
    agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=hamburguesa.id,
            cantidad=2
        ),
        1
    )

    agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=gaseosa.id,
            cantidad=3
        ),
        1
    )

    # Assert: verificar detalles y total
    detalles = db.query(DetallePedido).filter(
        DetallePedido.pedido_id == pedido.id
    ).all()

    assert len(detalles) == 2

    assert pedido.total == 16000

    subtotales = {
        detalle.nombre_producto: detalle.subtotal
        for detalle in detalles
    }

    assert subtotales["Hamburguesa"] == 10000
    assert subtotales["Gaseosa"] == 6000


def test_agregar_producto_no_disponible_retorna_none(db):
    # Arrange: crear cliente
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    # Crear producto no disponible
    producto = Producto(
        restaurante_id=1,
        nombre="Pizza",
        descripcion="Pizza muzzarella",
        precio=8000,
        disponible=False
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    # Crear pedido
    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    # Act: intentar agregar el producto
    detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=1
        ),
        1
    )

    # Assert: verificar que se rechace
    assert detalle is None
    assert pedido.total == 0
    assert len(pedido.detalles) == 0


def test_agregar_producto_de_otro_restaurante_retorna_none(db):
    # Arrange: crear segundo restaurante
    otro_restaurante = Restaurante(
        id=2,
        nombre="Otro restaurante",
        telefono="3519999999",
        direccion="Otra dirección",
        activo=True
    )

    db.add(otro_restaurante)
    db.flush()

    # Crear cliente asociado al restaurante 1
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    # Crear producto perteneciente al restaurante 2
    producto = Producto(
        restaurante_id=otro_restaurante.id,
        nombre="Pizza",
        descripcion="Pizza muzzarella",
        precio=8000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    # Crear pedido del restaurante 1
    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    # Act: intentar agregar producto del restaurante 2
    detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=1
        ),
        1
    )

    # Assert: verificar aislamiento
    assert detalle is None
    assert pedido.total == 0
    assert len(pedido.detalles) == 0


def test_agregar_detalle_a_pedido_confirmado_retorna_none(db):
    # Arrange: crear cliente
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    # Crear producto
    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    # Crear pedido
    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    # Confirmar pedido
    pedido.estado = "confirmado"
    db.commit()

    # Act: intentar agregar un producto
    detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=1
        ),
        1
    )

    # Assert: verificar que no permita modificarlo
    assert detalle is None
    assert pedido.total == 0
    assert len(pedido.detalles) == 0


def test_actualizar_cantidad_detalle_recalcula_subtotal_y_total(db):
    # Arrange: crear cliente
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    # Crear producto
    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    # Crear pedido
    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    # Agregar detalle inicial
    detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=2
        ),
        1
    )

    # Act: cambiar la cantidad de 2 a 5
    detalle_actualizado = actualizar_cantidad_detalle(
        db,
        pedido.id,
        detalle.id,
        DetallePedidoUpdate(cantidad=5),
        1
    )

    # Assert: verificar actualización
    assert detalle_actualizado.cantidad == 5
    assert detalle_actualizado.precio_unitario == 5000
    assert detalle_actualizado.subtotal == 25000

    assert pedido.total == 25000


def test_actualizar_cantidad_detalle_conserva_total_de_otros_productos(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    hamburguesa = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    gaseosa = Producto(
        restaurante_id=1,
        nombre="Gaseosa",
        descripcion="Gaseosa 500ml",
        precio=2000,
        disponible=True
    )

    db.add_all([hamburguesa, gaseosa])
    db.commit()

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    detalle_hamburguesa = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=hamburguesa.id,
            cantidad=2
        ),
        1
    )

    agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=gaseosa.id,
            cantidad=3
        ),
        1
    )

    detalle_actualizado = actualizar_cantidad_detalle(
        db,
        pedido.id,
        detalle_hamburguesa.id,
        DetallePedidoUpdate(cantidad=5),
        1
    )

    assert detalle_actualizado.subtotal == 25000
    assert pedido.total == 31000


def test_actualizar_detalle_conserva_precio_historico(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=2
        ),
        1
    )

    # El restaurante aumenta el precio del producto.
    producto.precio = 6000
    db.commit()

    # Modificamos la cantidad del detalle existente.
    detalle_actualizado = actualizar_cantidad_detalle(
        db,
        pedido.id,
        detalle.id,
        DetallePedidoUpdate(cantidad=3),
        1
    )

    assert producto.precio == 6000
    assert detalle_actualizado.precio_unitario == 5000
    assert detalle_actualizado.subtotal == 15000
    assert pedido.total == 15000


def test_actualizar_detalle_pedido_confirmado_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=2
        ),
        1
    )

    # Confirmamos el pedido.
    pedido.estado = "confirmado"
    db.commit()

    resultado = actualizar_cantidad_detalle(
        db,
        pedido.id,
        detalle.id,
        DetallePedidoUpdate(cantidad=5),
        1
    )

    assert resultado is None
    assert detalle.cantidad == 2
    assert pedido.total == 10000


def test_actualizar_detalle_inexistente_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    resultado = actualizar_cantidad_detalle(
        db,
        pedido.id,
        9999,
        DetallePedidoUpdate(cantidad=5),
        1
    )

    assert resultado is None
    assert pedido.total == 0


def test_actualizar_detalle_de_otro_pedido_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido_1 = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    pedido_2 = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 456"
        ),
        1
    )

    detalle = agregar_detalle(
        db,
        pedido_1.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=2
        ),
        1
    )

    resultado = actualizar_cantidad_detalle(
        db,
        pedido_2.id,
        detalle.id,
        DetallePedidoUpdate(cantidad=5),
        1
    )

    assert resultado is None
    assert detalle.cantidad == 2
    assert pedido_1.total == 10000
    assert pedido_2.total == 0


def test_eliminar_detalle_recalcula_total_pedido(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    hamburguesa = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    gaseosa = Producto(
        restaurante_id=1,
        nombre="Gaseosa",
        descripcion="Gaseosa 500ml",
        precio=2000,
        disponible=True
    )

    db.add_all([hamburguesa, gaseosa])
    db.commit()

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    detalle_hamburguesa = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=hamburguesa.id,
            cantidad=2
        ),
        1
    )

    agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=gaseosa.id,
            cantidad=3
        ),
        1
    )

    pedido_actualizado = eliminar_detalle(
        db,
        pedido.id,
        detalle_hamburguesa.id,
        1
    )

    assert pedido_actualizado is not None
    assert pedido_actualizado.total == 6000
    assert len(pedido_actualizado.detalles) == 1
    assert pedido_actualizado.detalles[0].producto_id == gaseosa.id


def test_eliminar_ultimo_detalle_deja_total_en_cero(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=2
        ),
        1
    )

    pedido_actualizado = eliminar_detalle(
        db,
        pedido.id,
        detalle.id,
        1
    )

    assert pedido_actualizado.total == 0
    assert len(pedido_actualizado.detalles) == 0


def test_eliminar_detalle_pedido_confirmado_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    detalle = agregar_detalle(
        db,
        pedido.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=2
        ),
        1
    )

    pedido.estado = "confirmado"
    db.commit()

    resultado = eliminar_detalle(
        db,
        pedido.id,
        detalle.id,
        1
    )

    assert resultado is None
    assert len(pedido.detalles) == 1
    assert pedido.total == 10000


def test_eliminar_detalle_inexistente_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    resultado = eliminar_detalle(
        db,
        pedido.id,
        9999,
        1
    )

    assert resultado is None
    assert pedido.total == 0


def test_eliminar_detalle_de_otro_pedido_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido_1 = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 123"
        ),
        1
    )

    pedido_2 = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Córdoba 456"
        ),
        1
    )

    detalle = agregar_detalle(
        db,
        pedido_1.id,
        DetallePedidoCreate(
            producto_id=producto.id,
            cantidad=2
        ),
        1
    )

    resultado = eliminar_detalle(
        db,
        pedido_2.id,
        detalle.id,
        1
    )

    assert resultado is None
    assert len(pedido_1.detalles) == 1
    assert pedido_1.total == 10000
    assert pedido_2.total == 0


def test_transiciones_pedido_validas():
    assert validar_transicion_estado("pendiente", "confirmado")
    assert validar_transicion_estado("pendiente", "cancelado")

    assert validar_transicion_estado("confirmado", "preparando")
    assert validar_transicion_estado("preparando", "listo")

    assert validar_transicion_estado("listo", "en_camino")
    assert validar_transicion_estado("listo", "entregado")

    assert validar_transicion_estado("en_camino", "entregado")


def test_transiciones_pedido_invalidas():
    assert not validar_transicion_estado("pendiente", "entregado")
    assert not validar_transicion_estado("confirmado", "entregado")
    assert not validar_transicion_estado("preparando", "pendiente")
    assert not validar_transicion_estado("entregado", "preparando")
    assert not validar_transicion_estado("cancelado", "confirmado")

def test_transiciones_delivery_desde_listo():
    assert validar_transicion_estado(
        "listo",
        "en_camino",
        "delivery"
    )

    assert not validar_transicion_estado(
        "listo",
        "entregado",
        "delivery"
    )


def test_transiciones_retiro_desde_listo():
    assert validar_transicion_estado(
        "listo",
        "entregado",
        "retiro"
    )

    assert not validar_transicion_estado(
        "listo",
        "en_camino",
        "retiro"
    )


def test_estado_desconocido_no_permite_transiciones():
    assert not validar_transicion_estado("desconocido", "confirmado")


def test_cambiar_estado_pedido_actualiza_estado(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.commit()

    datos = PedidoCreate(
        cliente_id=cliente.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456"
    )

    pedido = crear_pedido(
        db,
        datos,
        restaurante_id=1
    )

    pedido_actualizado = cambiar_estado_pedido(
        db,
        pedido.id,
        restaurante_id=1,
        nuevo_estado="confirmado"
    )

    assert pedido_actualizado is not None
    assert pedido_actualizado.estado == "confirmado"
    historial = db.query(HistorialPedido).filter(
        HistorialPedido.pedido_id == pedido.id
    ).order_by(
        HistorialPedido.fecha_cambio
    ).all()

    assert len(historial) == 2

    assert historial[0].estado_anterior is None
    assert historial[0].estado_nuevo == "pendiente"

    assert historial[1].estado_anterior == "pendiente"
    assert historial[1].estado_nuevo == "confirmado"

def test_cambiar_estado_pedido_rechaza_transicion_invalida(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)
    db.add(cliente)
    db.commit()

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Av. Colon 456"
        ),
        restaurante_id=1
    )

    resultado = cambiar_estado_pedido(
        db,
        pedido.id,
        restaurante_id=1,
        nuevo_estado="entregado"
    )

    assert resultado is None
    assert pedido.estado == "pendiente"


def test_cambiar_estado_pedido_inexistente_retorna_none(db):
    resultado = cambiar_estado_pedido(
        db,
        pedido_id=99999,
        restaurante_id=1,
        nuevo_estado="confirmado"
    )

    assert resultado is None


def test_cambiar_estado_pedido_de_otro_restaurante_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)
    db.add(cliente)
    db.commit()

    pedido = crear_pedido(
        db,
        PedidoCreate(
            cliente_id=cliente.id,
            tipo_entrega="delivery",
            direccion_entrega="Av. Colon 456"
        ),
        restaurante_id=1
    )

    resultado = cambiar_estado_pedido(
        db,
        pedido.id,
        restaurante_id=2,
        nuevo_estado="confirmado"
    )

    assert resultado is None
    assert pedido.estado == "pendiente"


def test_cambiar_estado_delivery_desde_listo(db):
    cliente = Cliente(
        nombre="Cliente delivery",
        telefono="3511234567",
        direccion="Córdoba"
    )
    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    restaurante = db.query(Restaurante).filter_by(id=1).first()
    cliente.restaurantes.append(restaurante)
    db.commit()

    datos = PedidoCreate(
        cliente_id=cliente.id,
        tipo_entrega="delivery",
        direccion_entrega="Córdoba 123"
    )
    pedido = crear_pedido(db, datos, restaurante_id=1)

    pedido.estado = "listo"
    db.commit()

    resultado_invalido = cambiar_estado_pedido(
        db, pedido.id, 1, "entregado"
    )
    assert resultado_invalido is None

    resultado_valido = cambiar_estado_pedido(
        db, pedido.id, 1, "en_camino"
    )
    assert resultado_valido.estado == "en_camino"


def test_cambiar_estado_retiro_desde_listo(db):
    cliente = Cliente(
        nombre="Cliente retiro",
        telefono="3519876543",
        direccion="Alta Gracia"
    )
    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    restaurante = db.query(Restaurante).filter_by(id=1).first()
    cliente.restaurantes.append(restaurante)
    db.commit()

    datos = PedidoCreate(
        cliente_id=cliente.id,
        tipo_entrega="retiro"
    )
    pedido = crear_pedido(db, datos, restaurante_id=1)

    pedido.estado = "listo"
    db.commit()

    resultado_invalido = cambiar_estado_pedido(
        db, pedido.id, 1, "en_camino"
    )
    assert resultado_invalido is None

    resultado_valido = cambiar_estado_pedido(
        db, pedido.id, 1, "entregado"
    )
    assert resultado_valido.estado == "entregado"


def test_solicitar_cancelacion_pedido_actualiza_solicitud(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.commit()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="confirmado",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = solicitar_cancelacion_pedido(
        db,
        pedido.id,
        restaurante.id
    )

    assert resultado is not None
    assert resultado.estado == "confirmado"
    assert resultado.solicitud_cancelacion == "pendiente"


def test_solicitar_cancelacion_pedido_inexistente_retorna_none(db):
    resultado = solicitar_cancelacion_pedido(
        db,
        pedido_id=9999,
        restaurante_id=1
    )

    assert resultado is None


def test_solicitar_cancelacion_pedido_de_otro_restaurante_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.commit()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = solicitar_cancelacion_pedido(
        db,
        pedido_id=pedido.id,
        restaurante_id=9999
    )

    assert resultado is None
    assert pedido.solicitud_cancelacion is None


def test_solicitar_cancelacion_pedido_entregado_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.commit()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="entregado",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = solicitar_cancelacion_pedido(
        db,
        pedido.id,
        restaurante.id
    )

    assert resultado is None
    assert pedido.solicitud_cancelacion is None


def test_solicitar_cancelacion_pedido_cancelado_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.commit()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="cancelado",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = solicitar_cancelacion_pedido(
        db,
        pedido.id,
        restaurante.id
    )

    assert resultado is None
    assert pedido.solicitud_cancelacion is None


def test_solicitar_cancelacion_pedido_con_solicitud_pendiente_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.commit()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="confirmado",
        solicitud_cancelacion="pendiente",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = solicitar_cancelacion_pedido(
        db,
        pedido.id,
        restaurante.id
    )

    assert resultado is None
    assert pedido.solicitud_cancelacion == "pendiente"


def test_solicitar_cancelacion_pedido_pendiente_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.commit()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = solicitar_cancelacion_pedido(
        db,
        pedido.id,
        restaurante.id
    )

    assert resultado is None
    assert pedido.solicitud_cancelacion is None


def test_cancelar_pedido_pendiente_actualiza_estado_y_registra_historial(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = cancelar_pedido_pendiente(
        db=db,
        pedido_id=pedido.id,
        restaurante_id=restaurante.id,
        motivo="El cliente ya no necesita el pedido"
    )

    assert resultado is not None
    assert resultado.estado == "cancelado"
    assert resultado.cancelado_por == "cliente"
    assert resultado.motivo_cancelacion == "El cliente ya no necesita el pedido"
    assert resultado.fecha_cancelacion is not None
    assert resultado.solicitud_cancelacion is None

    historial = db.query(HistorialPedido).filter(
        HistorialPedido.pedido_id == pedido.id
    ).order_by(HistorialPedido.id).all()

    assert historial[-1].estado_anterior == "pendiente"
    assert historial[-1].estado_nuevo == "cancelado"


def test_cancelar_pedido_confirmado_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="confirmado",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = cancelar_pedido_pendiente(
        db,
        pedido.id,
        restaurante.id,
        "El cliente cambió de opinión"
    )

    assert resultado is None
    assert pedido.estado == "confirmado"
    assert pedido.fecha_cancelacion is None


def test_cancelar_pedido_inexistente_retorna_none(db):
    resultado = cancelar_pedido_pendiente(
        db=db,
        pedido_id=9999,
        restaurante_id=1,
        motivo="Cancelación de prueba"
    )

    assert resultado is None


def test_cancelar_pedido_de_otro_restaurante_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = cancelar_pedido_pendiente(
        db,
        pedido.id,
        restaurante_id=999,
        motivo="Cancelación no autorizada"
    )

    assert resultado is None
    assert pedido.estado == "pendiente"
    assert pedido.fecha_cancelacion is None


def test_cancelar_pedido_con_motivo_vacio_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = cancelar_pedido_pendiente(
        db,
        pedido.id,
        restaurante.id,
        "   "
    )

    assert resultado is None
    assert pedido.estado == "pendiente"
    assert pedido.motivo_cancelacion is None


def test_cancelar_pedido_con_motivo_muy_largo_retorna_none(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == 1
    ).first()

    cliente.restaurantes.append(restaurante)

    db.add(cliente)
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante.id,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=1000
    )

    db.add(pedido)
    db.commit()

    resultado = cancelar_pedido_pendiente(
        db,
        pedido.id,
        restaurante.id,
        "A" * 256
    )

    assert resultado is None
    assert pedido.estado == "pendiente"
    assert pedido.motivo_cancelacion is None


def test_resolver_solicitud_cancelacion_aceptada(db):
    cliente = Cliente(
        nombre="Cliente Prueba",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        estado="confirmado",
        total=1500,
        solicitud_cancelacion="pendiente",
        tipo_entrega="delivery",
        direccion_entrega="Av. Belgrano 123"
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = resolver_solicitud_cancelacion_pedido(
        db=db,
        pedido_id=pedido.id,
        restaurante_id=1,
        decision="aceptada",
        motivo="El restaurante no puede completar el pedido."
    )

    # Verificar resolución de la solicitud
    assert resultado is not None
    assert resultado.estado == "cancelado"
    assert resultado.solicitud_cancelacion == "aceptada"
    assert resultado.cancelado_por == "restaurante"
    assert resultado.motivo_cancelacion == (
        "El restaurante no puede completar el pedido."
    )
    assert resultado.fecha_cancelacion is not None

    # Verificar historial
    historial = db.query(HistorialPedido).filter(
        HistorialPedido.pedido_id == pedido.id
    ).order_by(HistorialPedido.id).all()

    assert len(historial) == 2

    # Primer evento: resolución de solicitud
    assert historial[0].tipo_evento == "solicitud_cancelacion"
    assert historial[0].estado_anterior is None
    assert historial[0].estado_nuevo is None
    assert historial[0].detalle == (
        "Solicitud aceptada: "
        "El restaurante no puede completar el pedido."
    )

    # Segundo evento: cambio de estado
    assert historial[1].tipo_evento == "cambio_estado"
    assert historial[1].estado_anterior == "confirmado"
    assert historial[1].estado_nuevo == "cancelado"


def test_resolver_solicitud_cancelacion_rechazada(db):
    cliente = Cliente(
        nombre="Cliente Prueba",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        estado="confirmado",
        total=1500,
        solicitud_cancelacion="pendiente",
        tipo_entrega="delivery",
        direccion_entrega="Av. Belgrano 123"
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = resolver_solicitud_cancelacion_pedido(
        db=db,
        pedido_id=pedido.id,
        restaurante_id=1,
        decision="rechazada",
        motivo="El pedido ya está siendo preparado."
    )

    # Verificar que el pedido no fue cancelado
    assert resultado is not None
    assert resultado.estado == "confirmado"
    assert resultado.solicitud_cancelacion == "rechazada"
    assert resultado.cancelado_por is None
    assert resultado.motivo_cancelacion is None
    assert resultado.fecha_cancelacion is None

    # Verificar historial
    historial = db.query(HistorialPedido).filter(
        HistorialPedido.pedido_id == pedido.id
    ).order_by(HistorialPedido.id).all()

    assert len(historial) == 1

    assert historial[0].tipo_evento == "solicitud_cancelacion"
    assert historial[0].estado_anterior is None
    assert historial[0].estado_nuevo is None
    assert historial[0].detalle == (
        "Solicitud rechazada: "
        "El pedido ya está siendo preparado."
    )


def test_resolver_solicitud_cancelacion_sin_solicitud_pendiente(db):
    cliente = Cliente(
        nombre="Cliente Prueba",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        estado="confirmado",
        total=1500,
        solicitud_cancelacion=None,
        tipo_entrega="delivery",
        direccion_entrega="Av. Belgrano 123"
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = resolver_solicitud_cancelacion_pedido(
        db=db,
        pedido_id=pedido.id,
        restaurante_id=1,
        decision="aceptada",
        motivo="Motivo de prueba."
    )

    assert resultado is None
    assert pedido.estado == "confirmado"


def test_resolver_solicitud_cancelacion_decision_invalida(db):
    cliente = Cliente(
        nombre="Cliente Prueba",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        estado="confirmado",
        total=1500,
        solicitud_cancelacion="pendiente",
        tipo_entrega="delivery",
        direccion_entrega="Av. Belgrano 123"
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = resolver_solicitud_cancelacion_pedido(
        db=db,
        pedido_id=pedido.id,
        restaurante_id=1,
        decision="otra_decision",
        motivo="Motivo de prueba."
    )

    assert resultado is None
    assert pedido.estado == "confirmado"
    assert pedido.solicitud_cancelacion == "pendiente"


def test_resolver_solicitud_cancelacion_motivo_vacio(db):
    cliente = Cliente(
        nombre="Cliente Prueba",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        estado="confirmado",
        total=1500,
        solicitud_cancelacion="pendiente",
        tipo_entrega="delivery",
        direccion_entrega="Av. Belgrano 123"
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = resolver_solicitud_cancelacion_pedido(
        db=db,
        pedido_id=pedido.id,
        restaurante_id=1,
        decision="rechazada",
        motivo="   "
    )

    assert resultado is None
    assert pedido.estado == "confirmado"
    assert pedido.solicitud_cancelacion == "pendiente"


def test_resolver_solicitud_cancelacion_restaurante_incorrecto(db):
    cliente = Cliente(
        nombre="Cliente Prueba",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        estado="confirmado",
        total=1500,
        solicitud_cancelacion="pendiente",
        tipo_entrega="delivery",
        direccion_entrega="Av. Belgrano 123"
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = resolver_solicitud_cancelacion_pedido(
        db=db,
        pedido_id=pedido.id,
        restaurante_id=2,
        decision="aceptada",
        motivo="Motivo de prueba."
    )

    assert resultado is None
    assert pedido.estado == "confirmado"
    assert pedido.solicitud_cancelacion == "pendiente"

    historial = db.query(HistorialPedido).filter(
        HistorialPedido.pedido_id == pedido.id
    ).all()

    assert len(historial) == 0


def test_resolver_solicitud_cancelacion_pedido_inexistente(db):
    resultado = resolver_solicitud_cancelacion_pedido(
        db=db,
        pedido_id=99999,
        restaurante_id=1,
        decision="aceptada",
        motivo="Motivo de prueba."
    )

    assert resultado is None


def test_resolver_solicitud_cancelacion_pedido_entregado_retorna_none(db):
    cliente = Cliente(
        nombre="Cliente Prueba",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        estado="entregado",
        total=1500,
        solicitud_cancelacion="pendiente",
        tipo_entrega="delivery",
        direccion_entrega="Av. Belgrano 123"
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = resolver_solicitud_cancelacion_pedido(
        db=db,
        pedido_id=pedido.id,
        restaurante_id=1,
        decision="aceptada",
        motivo="Solicitud fuera de plazo."
    )

    assert resultado is None
    assert pedido.estado == "entregado"
    assert pedido.solicitud_cancelacion == "pendiente"

    historial = db.query(HistorialPedido).filter(
        HistorialPedido.pedido_id == pedido.id
    ).all()

    assert len(historial) == 0