
from sqlalchemy.orm import Session

from app.models.pedido import Pedido
from app.models.cliente import Cliente, ClienteRestaurante
from app.models.producto import Producto
from app.models.detalle_pedido import DetallePedido
from app.models.historial_pedido import HistorialPedido

from datetime import datetime, timezone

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

ESTADOS_SOLICITUD_CANCELACION = (
    "pendiente",
    "aceptada",
    "rechazada"
)

TRANSICIONES_PEDIDO = {
    "pendiente": ("confirmado", "cancelado"),
    "confirmado": ("preparando", "cancelado"),
    "preparando": ("listo", "cancelado"),
    "listo": ("en_camino", "entregado", "cancelado"),
    "en_camino": ("entregado", "cancelado"),
    "entregado": (),
    "cancelado": ()
}


def validar_transicion_estado(
    estado_actual: str,
    nuevo_estado: str,
    tipo_entrega: str | None = None
) -> bool:
    estados_permitidos = TRANSICIONES_PEDIDO.get(
        estado_actual,
        ()
    )

    if nuevo_estado not in estados_permitidos:
        return False

    if estado_actual == "listo" and tipo_entrega == "delivery":
        return nuevo_estado in ("en_camino", "cancelado")

    if estado_actual == "listo" and tipo_entrega == "retiro":
        return nuevo_estado in ("entregado", "cancelado")

    return True


def cambiar_estado_pedido(
    db: Session,
    pedido_id: int,
    restaurante_id: int,
    nuevo_estado: str
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

    if not pedido:
        return None

    if not validar_transicion_estado(
        pedido.estado,
        nuevo_estado,
        pedido.tipo_entrega
    ):
        return None

    try:
        estado_anterior = pedido.estado
        pedido.estado = nuevo_estado

        registro_historial = HistorialPedido(
            pedido_id=pedido.id,
            estado_anterior=estado_anterior,
            estado_nuevo=nuevo_estado
        )

        db.add(registro_historial)

        db.commit()
        db.refresh(pedido)

    except Exception:
        db.rollback()
        raise

    return pedido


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

    asociacion = db.query(ClienteRestaurante).filter(
        ClienteRestaurante.cliente_id == cliente.id,
        ClienteRestaurante.restaurante_id == restaurante_id,
    ).first()

    if asociacion is None:
        return None

    direccion_entrega = None

    if datos.tipo_entrega == "delivery":
        direccion_entrega = (
            datos.direccion_entrega
            if datos.direccion_entrega is not None
            else asociacion.direccion
        )

    nuevo_pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=restaurante_id,
        tipo_entrega=datos.tipo_entrega,
        direccion_entrega=direccion_entrega,
        estado="pendiente",
        total=0
    )

    try:
        db.add(nuevo_pedido)
        db.flush()

        historial_inicial = HistorialPedido(
            pedido_id=nuevo_pedido.id,
            estado_anterior=None,
            estado_nuevo=nuevo_pedido.estado
        )

        db.add(historial_inicial)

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


def obtener_historial_pedido(
    db: Session,
    pedido_id: int,
    restaurante_id: int
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

    if not pedido:
        return None

    return db.query(HistorialPedido).filter(
        HistorialPedido.pedido_id == pedido_id
    ).order_by(
        HistorialPedido.fecha_cambio,
        HistorialPedido.id
    ).all()


def solicitar_cancelacion_pedido(
    db: Session,
    pedido_id: int,
    restaurante_id: int
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

    if not pedido:
        return None

    if pedido.estado not in (
        "confirmado",
        "preparando",
        "listo",
        "en_camino"
    ):
        return None

    if pedido.solicitud_cancelacion == "pendiente":
        return None

    try:
        pedido.solicitud_cancelacion = "pendiente"

        db.commit()
        db.refresh(pedido)

    except Exception:
        db.rollback()
        raise

    return pedido


def cancelar_pedido_pendiente(
    db: Session,
    pedido_id: int,
    restaurante_id: int,
    motivo: str
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

    if not pedido:
        return None

    if pedido.estado != "pendiente":
        return None

    if not motivo or not motivo.strip():
        return None

    motivo = motivo.strip()

    if len(motivo) > 255:
        return None

    try:
        pedido.estado = "cancelado"
        pedido.cancelado_por = "cliente"
        pedido.motivo_cancelacion = motivo
        pedido.fecha_cancelacion = datetime.now(timezone.utc)
        pedido.solicitud_cancelacion = None

        historial = HistorialPedido(
            pedido_id=pedido.id,
            estado_anterior="pendiente",
            estado_nuevo="cancelado"
        )

        db.add(historial)

        db.commit()
        db.refresh(pedido)

    except Exception:
        db.rollback()
        raise

    return pedido


def resolver_solicitud_cancelacion_pedido(
    db: Session,
    pedido_id: int,
    restaurante_id: int,
    decision: str,
    motivo: str
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.restaurante_id == restaurante_id
    ).first()

    if not pedido:
        return None

    if pedido.estado not in (
        "confirmado",
        "preparando",
        "listo",
        "en_camino"
    ):
        return None

    if pedido.solicitud_cancelacion != "pendiente":
        return None

    if decision not in ("aceptada", "rechazada"):
        return None

    if not motivo or not motivo.strip():
        return None

    motivo = motivo.strip()

    if len(motivo) > 255:
        return None

    try:
        estado_anterior = pedido.estado
        pedido.solicitud_cancelacion = decision

        historial_solicitud = HistorialPedido(
            pedido_id=pedido.id,
            tipo_evento="solicitud_cancelacion",
            detalle=f"Solicitud {decision}: {motivo}"
        )

        db.add(historial_solicitud)

        if decision == "aceptada":
            pedido.estado = "cancelado"
            pedido.cancelado_por = "restaurante"
            pedido.motivo_cancelacion = motivo
            pedido.fecha_cancelacion = datetime.now(timezone.utc)

            historial_estado = HistorialPedido(
                pedido_id=pedido.id,
                tipo_evento="cambio_estado",
                estado_anterior=estado_anterior,
                estado_nuevo="cancelado"
            )

            db.add(historial_estado)

        db.commit()
        db.refresh(pedido)

    except Exception:
        db.rollback()
        raise

    return pedido
