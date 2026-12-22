
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.pedido import (
    PedidoCreate,
    PedidoResponse,
    DetallePedidoCreate,
    DetallePedidoUpdate,
    DetallePedidoResponse
)

from app.services.pedido_service import (
    crear_pedido,
    agregar_detalle,
    actualizar_cantidad_detalle,
    eliminar_detalle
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
