
from app.models.cliente import Cliente
from app.models.producto import Producto
from app.services.cliente_service import asociar_cliente_restaurante


def test_crear_pedido_endpoint(client, db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    respuesta = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": "Córdoba 123"
        }
    )

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["cliente_id"] == cliente.id
    assert datos["estado"] == "pendiente"
    assert datos["tipo_entrega"] == "delivery"
    assert datos["direccion_entrega"] == "Córdoba 123"
    assert datos["total"] == 0
    assert datos["detalles"] == []


def test_crear_pedido_cliente_no_asociado_endpoint(client, db):
    cliente = Cliente(
        nombre="Pedro López",
        telefono="3519876543",
        direccion="Alta Gracia"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    respuesta = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": "Alta Gracia 123"
        }
    )

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == (
        "Cliente no encontrado o no asociado al restaurante"
    )


def test_crear_pedido_delivery_sin_direccion_endpoint(client, db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    respuesta = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": None
        }
    )

    assert respuesta.status_code == 422


def test_agregar_detalle_endpoint(client, db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": "Córdoba 123"
        }
    )

    pedido_id = pedido.json()["id"]

    respuesta = client.post(
        f"/pedidos/{pedido_id}/detalles",
        json={
            "producto_id": producto.id,
            "cantidad": 2
        }
    )

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["producto_id"] == producto.id
    assert datos["nombre_producto"] == "Hamburguesa"
    assert datos["cantidad"] == 2
    assert datos["precio_unitario"] == 5000
    assert datos["subtotal"] == 10000
    

def test_actualizar_detalle_endpoint(client, db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": "Córdoba 123"
        }
    )

    pedido_id = pedido.json()["id"]

    detalle = client.post(
        f"/pedidos/{pedido_id}/detalles",
        json={
            "producto_id": producto.id,
            "cantidad": 2
        }
    )

    detalle_id = detalle.json()["id"]

    respuesta = client.put(
        f"/pedidos/{pedido_id}/detalles/{detalle_id}",
        json={
            "cantidad": 5
        }
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["cantidad"] == 5
    assert datos["precio_unitario"] == 5000
    assert datos["subtotal"] == 25000
    

def test_eliminar_detalle_endpoint(client, db):
    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    producto = Producto(
        restaurante_id=1,
        nombre="Hamburguesa",
        descripcion="Hamburguesa completa",
        precio=5000,
        disponible=True
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    pedido = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": "Córdoba 123"
        }
    )

    pedido_id = pedido.json()["id"]

    detalle = client.post(
        f"/pedidos/{pedido_id}/detalles",
        json={
            "producto_id": producto.id,
            "cantidad": 2
        }
    )

    detalle_id = detalle.json()["id"]

    respuesta = client.delete(
        f"/pedidos/{pedido_id}/detalles/{detalle_id}"
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["mensaje"] == "Producto eliminado del pedido"
    assert datos["total_actualizado"] == 0