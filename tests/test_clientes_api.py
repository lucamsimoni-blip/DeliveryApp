from unittest.mock import patch
from app.models.restaurante import Restaurante


def test_crear_cliente_endpoint(client):
    respuesta = client.post(
        "/clientes/",
        json={
            "nombre": "Juan Perez",
            "telefono": "3511234567",
            "direccion": "Av. Colón 123, Córdoba"
        }
    )

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["id"] is not None
    assert datos["nombre"] == "Juan Perez"
    assert datos["telefono"] == "3511234567"
    assert datos["direccion"] == "Av. Colón 123, Córdoba"
    
    
def test_listar_clientes_endpoint(client):
    respuesta = client.get("/clientes/")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert isinstance(datos, list)
    

def test_obtener_cliente_endpoint(client):
    respuesta_creacion = client.post(
        "/clientes/",
        json={
            "nombre": "Maria Gomez",
            "telefono": "3519876543",
            "direccion": "San Martín 450, Córdoba"
        }
    )

    cliente_id = respuesta_creacion.json()["id"]

    respuesta = client.get(f"/clientes/{cliente_id}")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["id"] == cliente_id
    assert datos["nombre"] == "Maria Gomez"
    assert datos["telefono"] == "3519876543"
    assert datos["direccion"] == "San Martín 450, Córdoba"
   

def test_obtener_cliente_inexistente_endpoint(client):
    respuesta = client.get("/clientes/99999")

    assert respuesta.status_code == 404

    datos = respuesta.json()

    assert datos["detail"] == "Cliente no encontrado"
    

def test_actualizar_cliente_endpoint(client):
    respuesta_creacion = client.post(
        "/clientes/",
        json={
            "nombre": "Juan Perez",
            "telefono": "3511234567",
            "direccion": "Av. Colón 123, Córdoba"
        }
    )

    cliente_id = respuesta_creacion.json()["id"]

    respuesta = client.put(
        f"/clientes/{cliente_id}",
        json={
            "nombre": "Juan Perez Actualizado",
            "telefono": "3517654321",
            "direccion": "Av. San Martín 500, Córdoba"
        }
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["id"] == cliente_id
    assert datos["nombre"] == "Juan Perez Actualizado"
    assert datos["telefono"] == "3517654321"
    assert datos["direccion"] == "Av. San Martín 500, Córdoba"
    
    
def test_eliminar_cliente_endpoint(client):
    respuesta_creacion = client.post(
        "/clientes/",
        json={
            "nombre": "Carlos Lopez",
            "telefono": "3511234567",
            "direccion": "Av. Colón 123, Córdoba"
        }
    )

    cliente_id = respuesta_creacion.json()["id"]

    respuesta = client.delete(f"/clientes/{cliente_id}")

    assert respuesta.status_code == 200

    datos = respuesta.json()
    assert datos["mensaje"] == "Cliente eliminado correctamente"

    respuesta_busqueda = client.get(f"/clientes/{cliente_id}")

    assert respuesta_busqueda.status_code == 404
    
    
def test_eliminar_cliente_inexistente_endpoint(client):
    respuesta = client.delete("/clientes/99999")

    assert respuesta.status_code == 404

    datos = respuesta.json()

    assert datos["detail"] == "Cliente no encontrado"


def test_crear_cliente_telefono_invalido_endpoint(client):
    respuesta = client.post(
        "/clientes/",
        json={
            "nombre": "Juan Perez",
            "telefono": "123",
            "direccion": "Av. Colón 123, Córdoba"
        }
    )

    assert respuesta.status_code == 422
    

def test_crear_cliente_direccion_invalida_endpoint(client):
    respuesta = client.post(
        "/clientes/",
        json={
            "nombre": "Juan Perez",
            "telefono": "3511234567",
            "direccion": "ABC"
        }
    )

    assert respuesta.status_code == 422
    

def test_crear_cliente_error_servidor(client):
    with patch(
        "app.api.clientes.crear_cliente",
        side_effect=Exception("Error simulado")
    ):
        respuesta = client.post(
            "/clientes/",
            json={
                "nombre": "Juan Perez",
                "telefono": "3511234567",
                "direccion": "Av. Colón 123, Córdoba"
            }
        )

    assert respuesta.status_code == 500

    datos = respuesta.json()

    assert datos["detail"] == "Error al crear el cliente"
    
    
def test_asociar_cliente_a_varios_restaurantes(client, db):
    # Crear un segundo restaurante
    segundo_restaurante = Restaurante(
        id=2,
        nombre="El Buen Sabor",
        telefono="3511111111",
        direccion="Córdoba Capital",
        activo=True
    )

    db.add(segundo_restaurante)
    db.flush()

    # Crear un cliente
    respuesta_creacion = client.post(
        "/clientes/",
        json={
            "nombre": "Juan Perez",
            "telefono": "3511234567",
            "direccion": "Av. Colón 123, Córdoba"
        }
    )

    assert respuesta_creacion.status_code == 201

    cliente_id = respuesta_creacion.json()["id"]

    # Asociarlo al restaurante 1
    respuesta_1 = client.post(
        f"/clientes/{cliente_id}/restaurantes/1"
    )

    assert respuesta_1.status_code == 200

    # Asociarlo también al restaurante 2
    respuesta_2 = client.post(
        f"/clientes/{cliente_id}/restaurantes/2"
    )

    assert respuesta_2.status_code == 200

    # Consultar los clientes del restaurante 1
    listado_1 = client.get("/clientes/restaurante/1")

    assert listado_1.status_code == 200
    assert len(listado_1.json()) == 1
    assert listado_1.json()[0]["id"] == cliente_id

    # Consultar los clientes del restaurante 2
    listado_2 = client.get("/clientes/restaurante/2")

    assert listado_2.status_code == 200
    assert len(listado_2.json()) == 1
    assert listado_2.json()[0]["id"] == cliente_id
    
    
def test_evitar_asociacion_duplicada(client, db):
    respuesta_creacion = client.post(
        "/clientes/",
        json={
            "nombre": "Juan Perez",
            "telefono": "3511234567",
            "direccion": "Av. Colón 123, Córdoba"
        }
    )

    cliente_id = respuesta_creacion.json()["id"]

    # Primera asociación
    respuesta_1 = client.post(
        f"/clientes/{cliente_id}/restaurantes/1"
    )

    assert respuesta_1.status_code == 200

    # Segunda asociación al mismo restaurante
    respuesta_2 = client.post(
        f"/clientes/{cliente_id}/restaurantes/1"
    )

    assert respuesta_2.status_code == 200

    # Comprobar que el cliente aparece una sola vez
    listado = client.get("/clientes/restaurante/1")

    assert listado.status_code == 200
    assert len(listado.json()) == 1
    assert listado.json()[0]["id"] == cliente_id
    

def test_asociar_cliente_inexistente(client):
    respuesta = client.post("/clientes/99999/restaurantes/1")

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "Cliente o restaurante no encontrado"
    
    
def test_asociar_restaurante_inexistente(client):
    respuesta_creacion = client.post(
        "/clientes/",
        json={
            "nombre": "Juan Perez",
            "telefono": "3511234567",
            "direccion": "Av. Colón 123, Córdoba"
        }
    )

    cliente_id = respuesta_creacion.json()["id"]

    respuesta = client.post(
        f"/clientes/{cliente_id}/restaurantes/99999"
    )

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "Cliente o restaurante no encontrado"