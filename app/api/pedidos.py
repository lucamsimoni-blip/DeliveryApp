
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.pedido import (
    PedidoCreate,
    PedidoResponse,
    DetallePedidoCreate,
    DetallePedidoUpdate,
    DetallePedidoResponse,
    PedidoEstadoUpdate,
    HistorialPedidoResponse,
    PedidoSolicitudCancelacionUpdate,
)

from app.services.pedido_service import (
    ESTADOS_PEDIDO,
    crear_pedido,
    agregar_detalle,
    actualizar_cantidad_detalle,
    eliminar_detalle,
    obtener_pedido,
    listar_pedidos,
    cambiar_estado_pedido,
    obtener_historial_pedido,
    resolver_solicitud_cancelacion_pedido
)


router = APIRouter(
    prefix="/pedidos",
    tags=["Pedidos"]
)


# ID temporal para las pruebas y el desarrollo.
# Más adelante se obtendrá desde la autenticación.
RESTAURANTE_ID = 1


@router.post("/", response_model=PedidoResponse, status_code=201)
def crear_pedido_endpoint(
    datos: PedidoCreate,
    db: Session = Depends(get_db)
):
    try:
        pedido = crear_pedido(
            db,
            datos,
            restaurante_id=RESTAURANTE_ID
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al crear el pedido"
        )

    if pedido is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado o no asociado al restaurante"
        )

    return pedido

@router.patch(
    "/{pedido_id}/estado",
    response_model=PedidoResponse
)
def cambiar_estado_pedido_endpoint(
    pedido_id: int,
    datos: PedidoEstadoUpdate,
    db: Session = Depends(get_db)
):
    try:
        pedido = cambiar_estado_pedido(
            db,
            pedido_id,
            restaurante_id=RESTAURANTE_ID,
            nuevo_estado=datos.nuevo_estado
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar el estado del pedido"
        )

    if pedido is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado o transición de estado no permitida"
        )

    return pedido

@router.post(
    "/{pedido_id}/detalles",
    response_model=DetallePedidoResponse,
    status_code=201
)
def agregar_detalle_endpoint(
    pedido_id: int,
    datos: DetallePedidoCreate,
    db: Session = Depends(get_db)
):
    try:
        detalle = agregar_detalle(
            db,
            pedido_id,
            datos,
            restaurante_id=RESTAURANTE_ID
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al agregar el producto al pedido"
        )

    if detalle is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido o producto no encontrado, no disponible o pedido no modificable"
        )

    return detalle


@router.put(
    "/{pedido_id}/detalles/{detalle_id}",
    response_model=DetallePedidoResponse
)
def actualizar_detalle_endpoint(
    pedido_id: int,
    detalle_id: int,
    datos: DetallePedidoUpdate,
    db: Session = Depends(get_db)
):
    try:
        detalle = actualizar_cantidad_detalle(
            db,
            pedido_id,
            detalle_id,
            datos,
            restaurante_id=RESTAURANTE_ID
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar el detalle del pedido"
        )

    if detalle is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido o detalle no encontrado, o pedido no modificable"
        )

    return detalle


@router.delete("/{pedido_id}/detalles/{detalle_id}")
def eliminar_detalle_endpoint(
    pedido_id: int,
    detalle_id: int,
    db: Session = Depends(get_db)
):
    try:
        pedido = eliminar_detalle(
            db,
            pedido_id,
            detalle_id,
            restaurante_id=RESTAURANTE_ID
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al eliminar el detalle del pedido"
        )

    if pedido is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido o detalle no encontrado, o pedido no modificable"
        )

    return {
        "mensaje": "Producto eliminado del pedido",
        "total_actualizado": pedido.total
    }


@router.get("/{pedido_id}", response_model=PedidoResponse)
def obtener_pedido_endpoint(
    pedido_id: int,
    db: Session = Depends(get_db)
):
    pedido = obtener_pedido(
        db,
        pedido_id,
        restaurante_id=RESTAURANTE_ID
    )

    if pedido is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    return pedido


@router.get("/", response_model=list[PedidoResponse])
def listar_pedidos_endpoint(
    estado: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    if estado is not None and estado not in ESTADOS_PEDIDO:
        raise HTTPException(
            status_code=422,
            detail="Estado de pedido inválido"
        )

    return listar_pedidos(
        db,
        restaurante_id=RESTAURANTE_ID,
        estado=estado
    )


@router.get(
    "/{pedido_id}/historial",
    response_model=list[HistorialPedidoResponse]
)
def obtener_historial_pedido_endpoint(
    pedido_id: int,
    db: Session = Depends(get_db)
):
    historial = obtener_historial_pedido(
        db,
        pedido_id,
        restaurante_id=RESTAURANTE_ID
    )

    if historial is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    return historial


@router.patch(
    "/{pedido_id}/solicitud-cancelacion",
    response_model=PedidoResponse
)
def resolver_solicitud_cancelacion_endpoint(
    pedido_id: int,
    datos: PedidoSolicitudCancelacionUpdate,
    db: Session = Depends(get_db)
):
    try:
        pedido = resolver_solicitud_cancelacion_pedido(
            db=db,
            pedido_id=pedido_id,
            restaurante_id=RESTAURANTE_ID,
            decision=datos.decision,
            motivo=datos.motivo
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al resolver la solicitud de cancelación"
        )

    if pedido is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "Pedido no encontrado o solicitud de cancelación "
                "no válida"
            )
        )

    return pedido