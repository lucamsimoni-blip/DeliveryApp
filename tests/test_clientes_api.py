from unittest.mock import patch

from app.models.cliente import ClienteRestaurante
from app.models.restaurante import Restaurante


def crear_cliente(client, nombre="Juan Perez", telefono="3511234567", dni=None):
    payload = {"nombre": nombre, "telefono": telefono}
    if dni is not None:
        payload["dni"] = dni
    return client.post("/clientes/", json=payload)


def test_crear_cliente_endpoint(client):
    respuesta = crear_cliente(client, dni="12.345.678")
    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["nombre"] == "Juan Perez"
    assert datos["dni"] == "12345678"
    assert "direccion" not in datos


def test_crear_cliente_sin_dni_endpoint(client):
    respuesta = crear_cliente(client)
    assert respuesta.status_code == 201
    assert respuesta.json()["dni"] is None


def test_crear_cliente_telefono_invalido_endpoint(client):
    assert client.post(
        "/clientes/", json={"nombre": "Juan Perez", "telefono": "123"}
    ).status_code == 422


def test_crear_cliente_nombre_invalido_endpoint(client):
    assert client.post(
        "/clientes/", json={"nombre": "A", "telefono": "3511234567"}
    ).status_code == 422


def test_crear_cliente_error_servidor(client):
    with patch("app.api.clientes.crear_cliente", side_effect=Exception("Error simulado")):
        respuesta = crear_cliente(client)
    assert respuesta.status_code == 500
    assert respuesta.json()["detail"] == "Error al crear el cliente"


def test_crear_cliente_dni_duplicado_retorna_conflict(client):
    assert crear_cliente(client, dni="12345678").status_code == 201
    respuesta = crear_cliente(
        client, nombre="Otro Cliente", telefono="3517654321", dni="12.345.678"
    )
    assert respuesta.status_code == 409


def test_asociar_cliente_a_restaurante(client):
    cliente = crear_cliente(client).json()
    respuesta = client.post(
        f"/clientes/{cliente['id']}/restaurantes/1",
        json={"direccion": "Av. Colon 123", "preferencias": "Sin cebolla"},
    )
    assert respuesta.status_code == 201
    assert respuesta.json()["direccion"] == "Av. Colon 123"


def test_asociar_cliente_sin_preferencias(client):
    cliente = crear_cliente(client).json()
    respuesta = client.post(
        f"/clientes/{cliente['id']}/restaurantes/1",
        json={"direccion": "Av. Colon 123"},
    )
    assert respuesta.status_code == 201
    assert respuesta.json()["preferencias"] is None


def test_asociar_cliente_a_varios_restaurantes(client, db):
    segundo = Restaurante(
        id=2,
        nombre="Restaurante 2",
        telefono="3510000002",
        direccion="Centro",
        activo=True,
    )
    db.add(segundo)
    db.flush()
    cliente = crear_cliente(client).json()
    primera = client.post(
        f"/clientes/{cliente['id']}/restaurantes/1",
        json={"direccion": "Direccion Uno"},
    )
    segunda = client.post(
        f"/clientes/{cliente['id']}/restaurantes/2",
        json={"direccion": "Direccion Dos"},
    )
    assert primera.status_code == 201
    assert segunda.status_code == 201
    assert primera.json()["direccion"] != segunda.json()["direccion"]


def test_listar_clientes_por_restaurante(client):
    cliente = crear_cliente(client).json()
    client.post(
        f"/clientes/{cliente['id']}/restaurantes/1",
        json={"direccion": "Av. Colon 123"},
    )
    respuesta = client.get("/clientes/restaurante/1")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert len(datos) == 1
    assert datos[0]["cliente"]["id"] == cliente["id"]
    assert datos[0]["direccion"] == "Av. Colon 123"


def test_evitar_asociacion_duplicada(client):
    cliente = crear_cliente(client).json()
    url = f"/clientes/{cliente['id']}/restaurantes/1"
    primera = client.post(url, json={"direccion": "Direccion Uno"})
    duplicada = client.post(url, json={"direccion": "Direccion Dos"})
    assert primera.status_code == 201
    assert duplicada.status_code == 200
    assert duplicada.json()["direccion"] == "Direccion Uno"


def test_actualizar_datos_cliente_restaurante(client):
    cliente = crear_cliente(client).json()
    url = f"/clientes/{cliente['id']}/restaurantes/1"
    client.post(url, json={"direccion": "Direccion Uno"})
    respuesta = client.put(
        url,
        json={"direccion": "Direccion Dos", "preferencias": "Sin gluten"},
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["direccion"] == "Direccion Dos"
    assert respuesta.json()["preferencias"] == "Sin gluten"


def test_actualizar_datos_asociacion_inexistente(client):
    respuesta = client.put(
        "/clientes/999/restaurantes/1",
        json={"direccion": "Direccion Dos"},
    )
    assert respuesta.status_code == 404


def test_asociar_cliente_inexistente(client):
    respuesta = client.post(
        "/clientes/999/restaurantes/1", json={"direccion": "Direccion Dos"}
    )
    assert respuesta.status_code == 404


def test_asociar_restaurante_inexistente(client):
    cliente = crear_cliente(client).json()
    respuesta = client.post(
        f"/clientes/{cliente['id']}/restaurantes/999",
        json={"direccion": "Direccion Dos"},
    )
    assert respuesta.status_code == 404


def test_asociar_cliente_con_direccion_invalida(client):
    cliente = crear_cliente(client).json()
    respuesta = client.post(
        f"/clientes/{cliente['id']}/restaurantes/1",
        json={"direccion": "ABC"},
    )
    assert respuesta.status_code == 422
