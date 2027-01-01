from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.cliente import (
    ClienteCreate,
    ClienteResponse,
    ClienteRestauranteCreate,
    ClienteRestauranteUpdate,
    ClienteRestauranteResponse,
    ClienteRestauranteDetalleResponse,
)
from app.services.cliente_service import (
    crear_cliente,
    asociar_cliente_restaurante,
    listar_clientes_por_restaurante,
    obtener_cliente_restaurante,
    actualizar_datos_restaurante,
)


router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.post("/", response_model=ClienteResponse, status_code=201)
def crear_cliente_endpoint(
    cliente: ClienteCreate,
    db: Session = Depends(get_db),
):
    try:
        return crear_cliente(db, cliente)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Ya existe un cliente registrado con ese DNI",
        )
    except Exception:
        raise HTTPException(status_code=500, detail="Error al crear el cliente")


@router.post(
    "/{cliente_id}/restaurantes/{restaurante_id}",
    response_model=ClienteRestauranteResponse,
)
def asociar_cliente_restaurante_endpoint(
    cliente_id: int,
    restaurante_id: int,
    datos: ClienteRestauranteCreate,
    response: Response,
    db: Session = Depends(get_db),
):
    existente = obtener_cliente_restaurante(db, cliente_id, restaurante_id)
    try:
        asociacion = asociar_cliente_restaurante(
            db, cliente_id, restaurante_id, datos.direccion, datos.preferencias
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="La asociación ya existe")
    except Exception:
        raise HTTPException(status_code=500, detail="Error al asociar el cliente")

    if asociacion is None:
        raise HTTPException(status_code=404, detail="Cliente o restaurante no encontrado")

    response.status_code = 200 if existente is not None else 201
    return asociacion


@router.get(
    "/restaurante/{restaurante_id}",
    response_model=list[ClienteRestauranteDetalleResponse],
)
def listar_clientes_por_restaurante_endpoint(
    restaurante_id: int,
    db: Session = Depends(get_db),
):
    return listar_clientes_por_restaurante(db, restaurante_id)


@router.put(
    "/{cliente_id}/restaurantes/{restaurante_id}",
    response_model=ClienteRestauranteResponse,
)
def actualizar_datos_cliente_restaurante_endpoint(
    cliente_id: int,
    restaurante_id: int,
    datos: ClienteRestauranteUpdate,
    db: Session = Depends(get_db),
):
    asociacion = obtener_cliente_restaurante(db, cliente_id, restaurante_id)
    if asociacion is None:
        raise HTTPException(
            status_code=404,
            detail="El cliente no está asociado a este restaurante",
        )
    try:
        return actualizar_datos_restaurante(
            db, asociacion, datos.direccion, datos.preferencias
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar los datos del cliente",
        )
