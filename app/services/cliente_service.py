from sqlalchemy.orm import Session

from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteUpdate


def crear_cliente(db: Session, datos: ClienteCreate):
    nuevo_cliente = Cliente(
        nombre=datos.nombre,
        telefono=datos.telefono,
        direccion=datos.direccion
    )

    try:
        db.add(nuevo_cliente)
        db.commit()
        db.refresh(nuevo_cliente)

    except Exception:
        db.rollback()
        raise

    return nuevo_cliente


def listar_clientes(db: Session):
    return db.query(Cliente).all()


def obtener_cliente(db: Session, cliente_id: int):
    return db.query(Cliente).filter(Cliente.id == cliente_id).first()


def actualizar_cliente(db: Session, cliente: Cliente, datos: ClienteUpdate):
    cliente.nombre = datos.nombre
    cliente.telefono = datos.telefono
    cliente.direccion = datos.direccion

    try:
        db.commit()
        db.refresh(cliente)
    except Exception:
        db.rollback()
        raise

    return cliente


def eliminar_cliente(db: Session, cliente: Cliente):
    try:
        db.delete(cliente)
        db.commit()
    except Exception:
        db.rollback()
        raise