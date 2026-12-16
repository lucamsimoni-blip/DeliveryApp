from sqlalchemy.orm import Session

from app.models.producto import Producto
from app.schemas.producto import ProductoCreate, ProductoUpdate


def crear_producto(db: Session, datos: ProductoCreate, restaurante_id: int):
    nuevo_producto = Producto(
        restaurante_id=restaurante_id,
        nombre=datos.nombre,
        descripcion=datos.descripcion,
        precio=datos.precio,
        disponible=datos.disponible
    )

    try:
        db.add(nuevo_producto)
        db.commit()
        db.refresh(nuevo_producto)

    except Exception:
        db.rollback()
        raise

    return nuevo_producto


def listar_productos(db: Session, restaurante_id: int):
    return db.query(Producto).filter(
        Producto.restaurante_id == restaurante_id
    ).all()


def obtener_producto(db: Session, producto_id: int, restaurante_id: int):
    return db.query(Producto).filter(
        Producto.id == producto_id,
        Producto.restaurante_id == restaurante_id
    ).first()


def actualizar_producto(db: Session, producto: Producto, datos: ProductoUpdate):
    producto.nombre = datos.nombre
    producto.descripcion = datos.descripcion
    producto.precio = datos.precio
    producto.disponible = datos.disponible

    try:
        db.commit()
        db.refresh(producto)

    except Exception:
        db.rollback()
        raise

    return producto


def eliminar_producto(db: Session, producto: Producto):
    try:
        db.delete(producto)
        db.commit()

    except Exception:
        db.rollback()
        raise