from sqlalchemy.orm import Session, joinedload

from app.models.cliente import Cliente, ClienteRestaurante
from app.models.restaurante import Restaurante
from app.schemas.cliente import ClienteCreate, ClienteUpdate


def crear_cliente(db: Session, datos: ClienteCreate):
    nuevo_cliente = Cliente(
        nombre=datos.nombre,
        telefono=datos.telefono,
        dni=datos.dni,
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
    restaurante_id: int,
    direccion: str,
    preferencias: str | None = None,
):
    cliente = db.query(Cliente).filter(Cliente.id == cliente_id).first()
    restaurante = db.query(Restaurante).filter(
        Restaurante.id == restaurante_id
    ).first()
    if cliente is None or restaurante is None:
        return None

    asociacion = obtener_cliente_restaurante(db, cliente_id, restaurante_id)
    if asociacion is not None:
        return asociacion

    asociacion = ClienteRestaurante(
        cliente_id=cliente_id,
        restaurante_id=restaurante_id,
        direccion=direccion,
        preferencias=preferencias,
    )
    try:
        db.add(asociacion)
        db.commit()
        db.refresh(asociacion)
    except Exception:
        db.rollback()
        raise
    return asociacion


def listar_clientes(db: Session):
    return db.query(Cliente).all()


def obtener_cliente(db: Session, cliente_id: int):
    return db.query(Cliente).filter(Cliente.id == cliente_id).first()


def actualizar_cliente(db: Session, cliente: Cliente, datos: ClienteUpdate):
    cliente.nombre = datos.nombre
    cliente.telefono = datos.telefono
    cliente.dni = datos.dni
    try:
        db.commit()
        db.refresh(cliente)
    except Exception:
        db.rollback()
        raise
    return cliente


def listar_clientes_por_restaurante(db: Session, restaurante_id: int):
    return (
        db.query(ClienteRestaurante)
        .options(joinedload(ClienteRestaurante.cliente))
        .filter(ClienteRestaurante.restaurante_id == restaurante_id)
        .all()
    )


def obtener_cliente_restaurante(
    db: Session,
    cliente_id: int,
    restaurante_id: int,
):
    return db.query(ClienteRestaurante).filter(
        ClienteRestaurante.cliente_id == cliente_id,
        ClienteRestaurante.restaurante_id == restaurante_id,
    ).first()


def actualizar_datos_restaurante(
    db: Session,
    asociacion: ClienteRestaurante,
    direccion: str,
    preferencias: str | None = None,
):
    asociacion.direccion = direccion
    asociacion.preferencias = preferencias
    try:
        db.commit()
        db.refresh(asociacion)
    except Exception:
        db.rollback()
        raise
    return asociacion
