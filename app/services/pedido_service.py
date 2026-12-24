
from sqlalchemy.orm import Session

from app.models.pedido import Pedido
from app.models.cliente import Cliente
from app.models.producto import Producto
from app.models.detalle_pedido import DetallePedido

from app.schemas.pedido import (
    PedidoCreate,
    DetallePedidoCreate,
    DetallePedidoUpdate
)

ESTADOS_PEDIDO = (
    "pendiente",
    "confirmado",
    "preparando",
    "listo",
    "en_camino",
    "entregado",
    "cancelado"
)


def crear_pedido(
    db: Session,
    datos: PedidoCreate,
    restaurante_id: int
):
    cliente = db.query(Cliente).filter(
        Cliente.id == datos.cliente_id
    ).first()

    if not cliente:
        return None

    if not any(
        restaurante.id == restaurante_id
        for restaurante in cliente.restaurantes
    ):
        return None

    nuevo_pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante_id,
        tipo_entrega=datos.tipo_entrega,
        direccion_entrega=datos.direccion_entrega,
        estado="pendiente",
        total=0
    )

    try:
        db.add(nuevo_pedido)
        db.commit()
        db.refresh(nuevo_pedido)

    except Exception:
        db.rollback()
        raise

    return nuevo_pedido


def agregar_detalle(
    db: Session,
    pedido_id: int,
    datos: DetallePedidoCreate,
    restaurante_id: int
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

    if not pedido:
        return None

    if pedido.estado != "pendiente":
        return None

    producto = db.query(Producto).filter(
        Producto.id == datos.producto_id,
        Producto.restaurante_id == restaurante_id
    ).first()

    if not producto or not producto.disponible:
        return None

    detalle = db.query(DetallePedido).filter(
        DetallePedido.pedido_id == pedido_id,
        DetallePedido.producto_id == producto.id
    ).first()

    try:
        if detalle:
            detalle.cantidad += datos.cantidad

            detalle.subtotal = (
                detalle.cantidad * detalle.precio_unitario
            )

        else:
            detalle = DetallePedido(
                pedido=pedido,
                producto_id=producto.id,
                nombre_producto=producto.nombre,
                cantidad=datos.cantidad,
                precio_unitario=producto.precio,
                subtotal=datos.cantidad * producto.precio
            )

            db.add(detalle)

        pedido.total = sum(
            item.subtotal for item in pedido.detalles
        )

        db.commit()
        db.refresh(detalle)
        db.refresh(pedido)

    except Exception:
        db.rollback()
        raise

    return detalle



def actualizar_cantidad_detalle(
    db: Session,
    pedido_id: int,
    detalle_id: int,
    datos: DetallePedidoUpdate,
    restaurante_id: int
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

    if not pedido:
        return None

    if pedido.estado != "pendiente":
        return None

    detalle = db.query(DetallePedido).filter(
        DetallePedido.id == detalle_id,
        DetallePedido.pedido_id == pedido_id
    ).first()

    if not detalle:
        return None

    try:
        detalle.cantidad = datos.cantidad

        detalle.subtotal = (
            detalle.cantidad * detalle.precio_unitario
        )

        pedido.total = sum(
            item.subtotal for item in pedido.detalles
        )

        db.commit()
        db.refresh(detalle)
        db.refresh(pedido)

    except Exception:
        db.rollback()
        raise

    return detalle


def eliminar_detalle(
    db: Session,
    pedido_id: int,
    detalle_id: int,
    restaurante_id: int
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

    if not pedido:
        return None

    if pedido.estado != "pendiente":
        return None

    detalle = db.query(DetallePedido).filter(
        DetallePedido.id == detalle_id,
        DetallePedido.pedido_id == pedido_id
    ).first()

    if not detalle:
        return None

    try:
        db.delete(detalle)
        db.flush()

        pedido.total = sum(
            item.subtotal for item in pedido.detalles
        )

        db.commit()
        db.refresh(pedido)

    except Exception:
        db.rollback()
        raise

    return pedido


def obtener_pedido(
    db: Session,
    pedido_id: int,
    restaurante_id: int
):
    return db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

def listar_pedidos(
    db: Session,
    restaurante_id: int,
    estado: str | None = None
):
    consulta = db.query(Pedido).filter(
        Pedido.restaurante_id == restaurante_id
    )

    if estado is not None:
        consulta = consulta.filter(
            Pedido.estado == estado
        )

    return consulta.order_by(
        Pedido.fecha.desc()
    ).all()