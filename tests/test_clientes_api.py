from unittest.mock import patch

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