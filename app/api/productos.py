
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.producto import (
    ProductoCreate,
    ProductoUpdate,
    ProductoResponse
)
from app.services.producto_service import (
    crear_producto,
    listar_productos,
    obtener_producto,
    actualizar_producto,
    eliminar_producto
)


router = APIRouter(
    prefix="/productos",
    tags=["Productos"]
)


# ID temporal para las pruebas y el desarrollo.
# Más adelante se obtendrá desde la autenticación.
RESTAURANTE_ID = 1


@router.post("/", response_model=ProductoResponse, status_code=201)
def crear_producto_endpoint(
    producto: ProductoCreate,
    db: Session = Depends(get_db)
):
    try:
        return crear_producto(
            db,
            producto,
            restaurante_id=RESTAURANTE_ID
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al crear el producto"
        )


@router.get("/", response_model=list[ProductoResponse])
def listar_productos_endpoint(
    db: Session = Depends(get_db)
):
    return listar_productos(
        db,
        restaurante_id=RESTAURANTE_ID
    )


@router.get("/{producto_id}", response_model=ProductoResponse)
def obtener_producto_endpoint(
    producto_id: int,
    db: Session = Depends(get_db)
):
    producto = obtener_producto(
        db,
        producto_id,
        restaurante_id=RESTAURANTE_ID
    )

    if producto is None:
        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    return producto


@router.put("/{producto_id}", response_model=ProductoResponse)
def actualizar_producto_endpoint(
    producto_id: int,
    datos: ProductoUpdate,
    db: Session = Depends(get_db)
):
    producto = obtener_producto(
        db,
        producto_id,
        restaurante_id=RESTAURANTE_ID
    )

    if producto is None:
        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    try:
        return actualizar_producto(db, producto, datos)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar el producto"
        )


@router.delete("/{producto_id}")
def eliminar_producto_endpoint(
    producto_id: int,
    db: Session = Depends(get_db)
):
    producto = obtener_producto(
        db,
        producto_id,
        restaurante_id=RESTAURANTE_ID
    )

    if producto is None:
        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    try:
        eliminar_producto(db, producto)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Error al eliminar el producto"
        )

    return {"mensaje": "Producto eliminado correctamente"}
