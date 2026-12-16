
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.cliente import (
    ClienteCreate,
    ClienteResponse,
    ClienteUpdate
)
from app.services.cliente_service import (
    crear_cliente,
    asociar_cliente_restaurante,
    listar_clientes,
    listar_clientes_por_restaurante,
    obtener_cliente,
    actualizar_cliente,
    eliminar_cliente
)


router = APIRouter(
    prefix="/clientes",
    tags=["Clientes"]
)


@router.post("/", response_model=ClienteResponse, status_code=201)
def crear_cliente_endpoint(
    cliente: ClienteCreate,
    db: Session = Depends(get_db)
):
    try:
        return crear_cliente(db, cliente)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al crear el cliente"
        )


@router.post("/{cliente_id}/restaurantes/{restaurante_id}")
def asociar_cliente_restaurante_endpoint(
    cliente_id: int,
    restaurante_id: int,
    db: Session = Depends(get_db)
):
    cliente = asociar_cliente_restaurante(
        db,
        cliente_id,
        restaurante_id
    )

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente o restaurante no encontrado"
        )

    return {
        "mensaje": "Cliente asociado al restaurante correctamente"
    }


@router.get("/", response_model=list[ClienteResponse])
def listar_clientes_endpoint(
    db: Session = Depends(get_db)
):
    return listar_clientes(db)


@router.get("/restaurante/{restaurante_id}", response_model=list[ClienteResponse])
def listar_clientes_por_restaurante_endpoint(
    restaurante_id: int,
    db: Session = Depends(get_db)
):
    return listar_clientes_por_restaurante(db, restaurante_id)


@router.get("/{cliente_id}", response_model=ClienteResponse)
def obtener_cliente_endpoint(
    cliente_id: int,
    db: Session = Depends(get_db)
):
    cliente = obtener_cliente(db, cliente_id)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    return cliente


@router.put("/{cliente_id}", response_model=ClienteResponse)
def actualizar_cliente_endpoint(
    cliente_id: int,
    datos: ClienteUpdate,
    db: Session = Depends(get_db)
):
    cliente = obtener_cliente(db, cliente_id)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    try:
        return actualizar_cliente(db, cliente, datos)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar el cliente"
        )


@router.delete("/{cliente_id}")
def eliminar_cliente_endpoint(
    cliente_id: int,
    db: Session = Depends(get_db)
):
    cliente = obtener_cliente(db, cliente_id)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    try:
        eliminar_cliente(db, cliente)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al eliminar el cliente"
        )

    return {
        "mensaje": "Cliente eliminado correctamente"
    }
