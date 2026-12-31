import pytest
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.models.cliente import Cliente, ClienteRestaurante
from app.models.restaurante import Restaurante
from app.schemas.cliente import ClienteCreate, ClienteUpdate
from app.services.cliente_service import (
    crear_cliente,
    listar_clientes,
    obtener_cliente,
    actualizar_cliente,
    asociar_cliente_restaurante,
    listar_clientes_por_restaurante,
    obtener_cliente_restaurante,
    actualizar_datos_restaurante,
)


def test_cliente_acepta_datos_validos_y_normaliza_dni():
    cliente = ClienteCreate(
        nombre="Juan Perez",
        telefono="3511234567",
        dni="12.345.678",
    )
    assert cliente.nombre == "Juan Perez"
    assert cliente.dni == "12345678"


def test_cliente_acepta_dni_opcional():
    assert ClienteCreate(nombre="Juan Perez", telefono="3511234567").dni is None


def test_cliente_normaliza_dni_vacio():
    assert ClienteCreate(
        nombre="Juan Perez", telefono="3511234567", dni=" - . "
    ).dni is None


@pytest.mark.parametrize(
    "payload",
    [
        {"nombre": "A", "telefono": "3511234567"},
        {"nombre": "Juan Perez", "telefono": "123"},
    ],
)
def test_cliente_rechaza_datos_invalidos(payload):
    with pytest.raises(ValidationError):
        ClienteCreate(**payload)


def test_crear_cliente_en_base_de_datos(db):
    cliente = crear_cliente(
        db,
        ClienteCreate(
            nombre="Maria Gomez",
            telefono="3519876543",
            dni="20.123.456",
        ),
    )
    assert cliente.id is not None
    assert cliente.dni == "20123456"
    assert not hasattr(cliente, "direccion")


def test_listar_y_obtener_clientes(db):
    creado = crear_cliente(
        db, ClienteCreate(nombre="Carlos Lopez", telefono="3514567890")
    )
    assert listar_clientes(db) == [creado]
    assert obtener_cliente(db, creado.id).nombre == "Carlos Lopez"
    assert obtener_cliente(db, 9999) is None


def test_actualizar_identidad_global_sin_direccion(db):
    cliente = crear_cliente(
        db, ClienteCreate(nombre="Pedro Gonzalez", telefono="3511111111")
    )
    actualizado = actualizar_cliente(
        db,
        cliente,
        ClienteUpdate(
            nombre="Pedro Gonzalez actualizado",
            telefono="3512222222",
            dni="30.456.789",
        ),
    )
    assert actualizado.nombre == "Pedro Gonzalez actualizado"
    assert actualizado.dni == "30456789"


def test_asociar_cliente_a_restaurante(db):
    cliente = crear_cliente(
        db, ClienteCreate(nombre="Laura Martinez", telefono="3511234567")
    )
    asociacion = asociar_cliente_restaurante(
        db, cliente.id, 1, "Av. Colon 123", "Sin cebolla"
    )
    assert asociacion is not None
    assert asociacion.direccion == "Av. Colon 123"
    assert asociacion.preferencias == "Sin cebolla"


def test_cliente_tiene_direcciones_distintas_por_restaurante(db):
    segundo = Restaurante(
        id=2,
        nombre="Restaurante 2",
        telefono="3510000002",
        direccion="Centro",
        activo=True,
    )
    db.add(segundo)
    db.flush()
    cliente = crear_cliente(
        db, ClienteCreate(nombre="Ana Fernandez", telefono="3513333333")
    )
    primera = asociar_cliente_restaurante(db, cliente.id, 1, "Direccion Uno")
    segunda = asociar_cliente_restaurante(db, cliente.id, 2, "Direccion Dos")
    assert primera.direccion == "Direccion Uno"
    assert segunda.direccion == "Direccion Dos"


def test_no_asociar_cliente_o_restaurante_inexistente(db):
    assert asociar_cliente_restaurante(db, 999, 1, "Direccion valida") is None
    assert asociar_cliente_restaurante(db, 1, 999, "Direccion valida") is None


def test_asociacion_duplicada_no_sobrescribe_datos(db):
    cliente = crear_cliente(
        db, ClienteCreate(nombre="Sofia Diaz", telefono="3514444444")
    )
    original = asociar_cliente_restaurante(db, cliente.id, 1, "Direccion original")
    duplicada = asociar_cliente_restaurante(db, cliente.id, 1, "Direccion nueva")
    assert duplicada.cliente_id == original.cliente_id
    assert duplicada.direccion == "Direccion original"


def test_listar_clientes_por_restaurante(db):
    cliente = crear_cliente(
        db, ClienteCreate(nombre="Martin Ruiz", telefono="3515555555")
    )
    asociar_cliente_restaurante(db, cliente.id, 1, "San Martin 500")
    asociaciones = listar_clientes_por_restaurante(db, 1)
    assert len(asociaciones) == 1
    assert asociaciones[0].cliente.nombre == "Martin Ruiz"


def test_obtener_y_actualizar_asociacion(db):
    cliente = crear_cliente(
        db, ClienteCreate(nombre="Lucia Torres", telefono="3516666666")
    )
    asociacion = asociar_cliente_restaurante(db, cliente.id, 1, "Direccion vieja")
    encontrada = obtener_cliente_restaurante(db, cliente.id, 1)
    actualizada = actualizar_datos_restaurante(
        db, encontrada, "Direccion nueva", "Preferencia"
    )
    assert actualizada.direccion == "Direccion nueva"
    assert actualizada.preferencias == "Preferencia"


def test_obtener_asociacion_inexistente(db):
    assert obtener_cliente_restaurante(db, 999, 1) is None


def test_dni_unico_en_base_de_datos(db):
    crear_cliente(
        db, ClienteCreate(nombre="Cliente Uno", telefono="3511111111", dni="12345678")
    )
    with pytest.raises(IntegrityError):
        crear_cliente(
            db, ClienteCreate(nombre="Cliente Dos", telefono="3512222222", dni="12.345.678")
        )
