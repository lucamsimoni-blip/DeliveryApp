from app.models.cliente import Cliente
from tests.helpers import crear_cliente_para_pedido
from app.models.pedido import Pedido
from app.models.producto import Producto
from app.models.restaurante import Restaurante
from app.models.detalle_pedido import DetallePedido
from sqlalchemy.exc import IntegrityError
from tests.conftest import db
import pytest



def test_crear_pedido_asociado_a_cliente_y_restaurante(db):
    cliente = crear_cliente_para_pedido(db,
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
    cliente = crear_cliente_para_pedido(db,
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
    cliente = crear_cliente_para_pedido(db,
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
    cliente = crear_cliente_para_pedido(db,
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
    cliente = crear_cliente_para_pedido(db,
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
