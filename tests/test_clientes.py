import pytest
from pydantic import ValidationError

from app.schemas.cliente import ClienteCreate, ClienteUpdate
from app.services.cliente_service import crear_cliente, listar_clientes, obtener_cliente, actualizar_cliente, eliminar_cliente
from app.models.cliente import Cliente
from app.services.cliente_service import actualizar_cliente


def test_cliente_acepta_datos_validos():
    cliente = ClienteCreate(
        nombre="Juan Perez",
        telefono="3511234567",
        direccion="Av. Belgrano 123"
    )

    assert cliente.nombre == "Juan Perez"
    assert cliente.telefono == "3511234567"
    assert cliente.direccion == "Av. Belgrano 123"


def test_cliente_rechaza_nombre_demasiado_corto():
    with pytest.raises(ValidationError):
        ClienteCreate(
            nombre="A",
            telefono="3511234567",
            direccion="Av. Belgrano 123"
        )


def test_cliente_rechaza_telefono_demasiado_corto():
    with pytest.raises(ValidationError):
        ClienteCreate(
            nombre="Juan Perez",
            telefono="123",
            direccion="Av. Belgrano 123"
        )


def test_cliente_rechaza_direccion_demasiado_corta():
    with pytest.raises(ValidationError):
        ClienteCreate(
            nombre="Juan Perez",
            telefono="3511234567",
            direccion="ABC"
        )


def test_crear_cliente_en_base_de_datos(db):
    datos = ClienteCreate(
        nombre="Maria Gomez",
        telefono="3519876543",
        direccion="San Martin 456"
    )

    cliente = crear_cliente(db, datos)

    assert cliente.id is not None
    assert cliente.nombre == "Maria Gomez"
    assert cliente.telefono == "3519876543"
    assert cliente.direccion == "San Martin 456"
    

def test_listar_clientes(db):
    datos = ClienteCreate(
        nombre="Carlos Lopez",
        telefono="3514567890",
        direccion="Belgrano 789"
    )

    crear_cliente(db, datos)

    clientes = listar_clientes(db)

    assert len(clientes) == 1
    assert clientes[0].nombre == "Carlos Lopez"
    assert clientes[0].telefono == "3514567890"
    assert clientes[0].direccion == "Belgrano 789"


def test_obtener_cliente_por_id(db):
    datos = ClienteCreate(
        nombre="Laura Martinez",
        telefono="3511234567",
        direccion="Av. Colon 123"
    )

    cliente_creado = crear_cliente(db, datos)

    cliente_encontrado = obtener_cliente(db, cliente_creado.id)

    assert cliente_encontrado is not None
    assert cliente_encontrado.id == cliente_creado.id
    assert cliente_encontrado.nombre == "Laura Martinez"
    assert cliente_encontrado.telefono == "3511234567"
    assert cliente_encontrado.direccion == "Av. Colon 123"
    
    
def test_obtener_cliente_inexistente(db):
    cliente = obtener_cliente(db, 9999)

    assert cliente is None
    

def test_actualizar_cliente(db):
    datos_iniciales = ClienteCreate(
        nombre="Pedro Gonzalez",
        telefono="3511111111",
        direccion="San Juan 100"
    )

    cliente = crear_cliente(db, datos_iniciales)

    nuevos_datos = ClienteUpdate(
        nombre="Pedro Gonzalez actualizado",
        telefono="3512222222",
        direccion="Av. Libertador 500"
    )

    cliente_actualizado = actualizar_cliente(
        db,
        cliente,
        nuevos_datos
    )

    assert cliente_actualizado.nombre == "Pedro Gonzalez actualizado"
    assert cliente_actualizado.telefono == "3512222222"
    assert cliente_actualizado.direccion == "Av. Libertador 500"
    

def test_eliminar_cliente(db):
    datos = ClienteCreate(
        nombre="Ana Fernandez",
        telefono="3513333333",
        direccion="Rivadavia 250"
    )

    cliente = crear_cliente(db, datos)

    eliminar_cliente(db, cliente)

    cliente_eliminado = obtener_cliente(db, cliente.id)

    assert cliente_eliminado is None