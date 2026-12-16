from sqlalchemy.orm import Session

from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteUpdate
from app.models.restaurante import Restaurante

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


def asociar_cliente_restaurante(
    db: Session,
    cliente_id: int,
    restaurante_id: int
):
    cliente = db.query(Cliente).filter(
        Cliente.id == cliente_id
    ).first()

    restaurante = db.query(Restaurante).filter(
        Restaurante.id == restaurante_id
    ).first()

    if not cliente or not restaurante:
        return None

    if restaurante not in cliente.restaurantes:
        cliente.restaurantes.append(restaurante)

    try:
        db.commit()
        db.refresh(cliente)
    except Exception:
        db.rollback()
        raise

    return cliente


def listar_clientes(db: Session):
    return db.query(Cliente).all()


def listar_clientes_por_restaurante(
    db: Session,
    restaurante_id: int
):
    return db.query(Cliente).join(
        Cliente.restaurantes
    ).filter(
        Restaurante.id == restaurante_id
    ).distinct().all()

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