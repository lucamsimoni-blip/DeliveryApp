from unittest.mock import patch

def test_crear_producto_endpoint(client):
    respuesta = client.post(
        "/productos/",
        json={
            "nombre": "Hamburguesa completa",
            "descripcion": "Hamburguesa con queso y panceta",
            "precio": 8500,
            "disponible": True
        }
    )

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["id"] is not None
    assert datos["nombre"] == "Hamburguesa completa"
    assert datos["precio"] == 8500
    assert datos["disponible"] is True
    

def test_listar_productos_endpoint(client):
    respuesta = client.get("/productos/")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert isinstance(datos, list)
    

def test_obtener_producto_endpoint(client):
    respuesta_creacion = client.post(
        "/productos/",
        json={
            "nombre": "Pizza muzzarella",
            "descripcion": "Pizza clásica",
            "precio": 7500,
            "disponible": True
        }
    )

    producto_id = respuesta_creacion.json()["id"]

    respuesta = client.get(f"/productos/{producto_id}")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["id"] == producto_id
    assert datos["nombre"] == "Pizza muzzarella"
    assert datos["precio"] == 7500
    assert datos["disponible"] is True


def test_obtener_producto_inexistente_endpoint(client):
    respuesta = client.get("/productos/99999")

    assert respuesta.status_code == 404

    datos = respuesta.json()

    assert datos["detail"] == "Producto no encontrado"
    


def test_actualizar_producto_endpoint(client):
    respuesta_creacion = client.post(
        "/productos/",
        json={
            "nombre": "Hamburguesa simple",
            "descripcion": "Hamburguesa clásica",
            "precio": 6000,
            "disponible": True
        }
    )

    producto_id = respuesta_creacion.json()["id"]

    respuesta = client.put(
        f"/productos/{producto_id}",
        json={
            "nombre": "Hamburguesa doble",
            "descripcion": "Hamburguesa con doble carne",
            "precio": 9500,
            "disponible": True
        }
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["id"] == producto_id
    assert datos["nombre"] == "Hamburguesa doble"
    assert datos["precio"] == 9500
    


def test_eliminar_producto_endpoint(client):
    respuesta_creacion = client.post(
        "/productos/",
        json={
            "nombre": "Pizza napolitana",
            "descripcion": "Pizza con tomate y ajo",
            "precio": 9000,
            "disponible": True
        }
    )

    producto_id = respuesta_creacion.json()["id"]

    respuesta = client.delete(f"/productos/{producto_id}")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["mensaje"] == "Producto eliminado correctamente"

    respuesta_busqueda = client.get(f"/productos/{producto_id}")

    assert respuesta_busqueda.status_code == 404
    

def test_actualizar_producto_inexistente_endpoint(client):
    respuesta = client.put(
        "/productos/99999",
        json={
            "nombre": "Producto inexistente",
            "descripcion": "Prueba de error",
            "precio": 5000,
            "disponible": True
        }
    )

    assert respuesta.status_code == 404

    datos = respuesta.json()

    assert datos["detail"] == "Producto no encontrado"
    
    
def test_eliminar_producto_inexistente_endpoint(client):
    respuesta = client.delete("/productos/99999")

    assert respuesta.status_code == 404

    datos = respuesta.json()

    assert datos["detail"] == "Producto no encontrado"
    

def test_crear_producto_precio_invalido_endpoint(client):
    respuesta = client.post(
        "/productos/",
        json={
            "nombre": "Pizza especial",
            "descripcion": "Pizza de prueba",
            "precio": -5000,
            "disponible": True
        }
    )

    assert respuesta.status_code == 422
    
    
def test_crear_producto_nombre_invalido_endpoint(client):
    respuesta = client.post(
        "/productos/",
        json={
            "nombre": "A",
            "descripcion": "Producto de prueba",
            "precio": 5000,
            "disponible": True
        }
    )

    assert respuesta.status_code == 422
    
    
def test_crear_producto_sin_nombre_endpoint(client):
    respuesta = client.post(
        "/productos/",
        json={
            "descripcion": "Producto sin nombre",
            "precio": 5000,
            "disponible": True
        }
    )

    assert respuesta.status_code == 422

    datos = respuesta.json()

    assert datos["detail"][0]["loc"] == ["body", "nombre"]
    
    
def test_crear_producto_precio_cero_endpoint(client):
    respuesta = client.post(
        "/productos/",
        json={
            "nombre": "Pizza de prueba",
            "descripcion": "Producto con precio cero",
            "precio": 0,
            "disponible": True
        }
    )

    assert respuesta.status_code == 422
    
    
def test_crear_producto_precio_no_numerico_endpoint(client):
    respuesta = client.post(
        "/productos/",
        json={
            "nombre": "Pizza especial",
            "descripcion": "Producto de prueba",
            "precio": "caro",
            "disponible": True
        }
    )

    assert respuesta.status_code == 422
    
    
def test_crear_producto_disponibilidad_invalida_endpoint(client):
    respuesta = client.post(
        "/productos/",
        json={
            "nombre": "Pizza especial",
            "descripcion": "Producto de prueba",
            "precio": 8500,
            "disponible": "quizas"
        }
    )

    assert respuesta.status_code == 422
    
    
def test_actualizar_producto_precio_invalido_endpoint(client):
    respuesta_creacion = client.post(
        "/productos/",
        json={
            "nombre": "Pizza muzzarella",
            "descripcion": "Pizza clásica",
            "precio": 7500,
            "disponible": True
        }
    )

    producto_id = respuesta_creacion.json()["id"]

    respuesta = client.put(
        f"/productos/{producto_id}",
        json={
            "nombre": "Pizza muzzarella",
            "descripcion": "Pizza clásica",
            "precio": -1000,
            "disponible": True
        }
    )

    assert respuesta.status_code == 422
    
    
def test_actualizar_producto_invalido_no_modifica_datos(client):
    respuesta_creacion = client.post(
        "/productos/",
        json={
            "nombre": "Pizza muzzarella",
            "descripcion": "Pizza clásica",
            "precio": 7500,
            "disponible": True
        }
    )

    producto_id = respuesta_creacion.json()["id"]

    respuesta_actualizacion = client.put(
        f"/productos/{producto_id}",
        json={
            "nombre": "Pizza modificada",
            "descripcion": "Intento de modificación",
            "precio": -1000,
            "disponible": False
        }
    )

    assert respuesta_actualizacion.status_code == 422

    respuesta_consulta = client.get(f"/productos/{producto_id}")

    assert respuesta_consulta.status_code == 200

    datos = respuesta_consulta.json()

    assert datos["nombre"] == "Pizza muzzarella"
    assert datos["precio"] == 7500
    assert datos["disponible"] is True
    
    
def test_crear_producto_error_servidor(client):
    with patch(
        "app.api.productos.crear_producto",
        side_effect=Exception("Error simulado")
    ):
        respuesta = client.post(
            "/productos/",
            json={
                "nombre": "Hamburguesa completa",
                "descripcion": "Hamburguesa con queso",
                "precio": 8500,
                "disponible": True
            }
        )

    assert respuesta.status_code == 500

    datos = respuesta.json()

    assert datos["detail"] == "Error al crear el producto"
    
    
def test_actualizar_producto_error_servidor(client):
    respuesta_creacion = client.post(
        "/productos/",
        json={
            "nombre": "Pizza muzzarella",
            "descripcion": "Pizza clásica",
            "precio": 7500,
            "disponible": True
        }
    )

    producto_id = respuesta_creacion.json()["id"]

    with patch(
        "app.api.productos.actualizar_producto",
        side_effect=Exception("Error simulado")
    ):
        respuesta = client.put(
            f"/productos/{producto_id}",
            json={
                "nombre": "Pizza especial",
                "descripcion": "Pizza con ingredientes extra",
                "precio": 9500,
                "disponible": True
            }
        )

    assert respuesta.status_code == 500

    datos = respuesta.json()

    assert datos["detail"] == "Error al actualizar el producto"
    

def test_eliminar_producto_error_servidor(client):
    respuesta_creacion = client.post(
        "/productos/",
        json={
            "nombre": "Pizza napolitana",
            "descripcion": "Pizza con tomate y ajo",
            "precio": 9000,
            "disponible": True
        }
    )

    producto_id = respuesta_creacion.json()["id"]

    with patch(
        "app.api.productos.eliminar_producto",
        side_effect=Exception("Error simulado")
    ):
        respuesta = client.delete(f"/productos/{producto_id}")

    assert respuesta.status_code == 500

    datos = respuesta.json()

    assert datos["detail"] == "Error al eliminar el producto"