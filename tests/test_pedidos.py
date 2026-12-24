from app.models.cliente import Cliente
from app.models.pedido import Pedido
from app.models.producto import Producto
from app.models.restaurante import Restaurante
from app.schemas.pedido import DetallePedidoCreate, PedidoCreate, DetallePedidoUpdate
from app.services.cliente_service import asociar_cliente_restaurante
from app.services.pedido_service import agregar_detalle, crear_pedido, actualizar_cantidad_detalle, eliminar_detalle
from app.models.detalle_pedido import DetallePedido
from sqlalchemy.exc import IntegrityError
import pytest

from tests.conftest import db

def test_crear_pedido_asociado_a_cliente_y_restaurante(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    assert pedido.id is not None
    assert pedido.cliente_id == cliente.id
    assert pedido.restaurante_id == 1
    assert pedido.tipo_entrega == "delivery"
    assert pedido.estado == "pendiente"
    assert pedido.cliente.nombre == "Juan Perez"


def test_pedido_rechaza_total_negativo(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    db.add(cliente)
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=-500
    )

    db.add(pedido)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_detalle_pedido_rechaza_cantidad_cero(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add_all([cliente, producto])
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.flush()

    detalle = DetallePedido(
        pedido_id=pedido.id,
        producto_id=producto.id,
        nombre_producto=producto.nombre,
        cantidad=0,
        precio_unitario=producto.precio,
        subtotal=0
    )

    db.add(detalle)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_detalle_pedido_rechaza_precio_negativo(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add_all([cliente, producto])
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.flush()

    detalle = DetallePedido(
        pedido_id=pedido.id,
        producto_id=producto.id,
        nombre_producto=producto.nombre,
        cantidad=1,
        precio_unitario=-500,
        subtotal=0
    )

    db.add(detalle)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_detalle_pedido_rechaza_subtotal_negativo(db):
    cliente = Cliente(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add_all([cliente, producto])
    db.flush()

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="delivery",
        direccion_entrega="Av. Colon 456",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.flush()

    detalle = DetallePedido(
        pedido_id=pedido.id,
        producto_id=producto.id,
        nombre_producto=producto.nombre,
        cantidad=1,
        precio_unitario=5000,
        subtotal=-500
    )

    db.add(detalle)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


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

def test_obtener_pedido_por_id(db):
    from app.services.pedido_service import obtener_pedido

    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = obtener_pedido(
        db,
        pedido.id,
        restaurante_id=1
    )

    assert resultado is not None
    assert resultado.id == pedido.id
    assert resultado.cliente_id == cliente.id


def test_obtener_pedido_de_otro_restaurante_retorna_none(db):
    from app.services.pedido_service import obtener_pedido

    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = obtener_pedido(
        db,
        pedido.id,
        restaurante_id=2
    )

    assert resultado is None

def test_listar_pedidos_por_restaurante(db):
    from app.services.pedido_service import listar_pedidos

    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()

    resultado = listar_pedidos(db, restaurante_id=1)

    assert len(resultado) == 1
    assert resultado[0].id == pedido.id
    assert resultado[0].restaurante_id == 1

def test_listar_pedidos_excluye_otros_restaurantes(db):
    from app.services.pedido_service import listar_pedidos

    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()

    resultado = listar_pedidos(db, restaurante_id=2)

    assert len(resultado) == 0


def test_listar_pedidos_filtrados_por_estado(db):
    from app.services.pedido_service import listar_pedidos

    cliente = Cliente(
        nombre="Cliente de prueba",
        telefono="3511111111",
        direccion="Calle Falsa 123"
    )
    db.add(cliente)
    db.flush()

    cliente.restaurantes.append(
        db.query(Restaurante).filter_by(id=1).first()
    )
    db.flush()

    pedido_pendiente = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    pedido_confirmado = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="confirmado",
        total=0
    )

    db.add_all([pedido_pendiente, pedido_confirmado])
    db.flush()

    resultado = listar_pedidos(
        db,
        restaurante_id=1,
        estado="pendiente"
    )

    assert len(resultado) == 1
    assert resultado[0].estado == "pendiente"


def test_listar_pedidos_cancelados(db):
    from app.services.pedido_service import listar_pedidos

    cliente = Cliente(
        nombre="Cliente de prueba",
        telefono="3511111111",
            direccion="Calle de prueba 123"
    )
    db.add(cliente)
    db.flush()

    cliente.restaurantes.append(
        db.query(Restaurante).filter_by(id=1).first()
    )
    db.flush()

    pedido_cancelado = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="cancelado",
        total=0
    )

    pedido_pendiente = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add_all([pedido_cancelado, pedido_pendiente])
    db.flush()

    resultado = listar_pedidos(
        db,
        restaurante_id=1,
        estado="cancelado"
    )

    assert len(resultado) == 1
    assert resultado[0].estado == "cancelado"
