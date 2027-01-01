from app.models.cliente import ClienteRestaurante
from tests.helpers import crear_cliente_para_pedido
from app.models.pedido import Pedido
from app.models.restaurante import Restaurante
from app.models.producto import Producto
from app.services.cliente_service import asociar_cliente_restaurante


def test_crear_pedido_delivery_sin_direccion_endpoint(client, db):
    cliente = crear_cliente_para_pedido(
        db,
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    respuesta = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": None
        }
    )

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["direccion_entrega"] == "Córdoba"

    asociacion = db.query(ClienteRestaurante).filter_by(
        cliente_id=cliente.id,
        restaurante_id=1
    ).first()

    assert asociacion.direccion == "Córdoba"


def test_crear_pedido_cliente_no_asociado_endpoint(client, db):
    cliente = crear_cliente_para_pedido(db,
        asociar=False,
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
    cliente = crear_cliente_para_pedido(
        db,
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    respuesta = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": None
        }
    )

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["direccion_entrega"] == "Córdoba"

    asociacion = db.query(
        __import__(
            "app.models.cliente",
            fromlist=["ClienteRestaurante"]
        ).ClienteRestaurante
    ).filter_by(
        cliente_id=cliente.id,
        restaurante_id=1
    ).first()

    assert asociacion.direccion == "Córdoba"


def test_crear_pedido_delivery_con_direccion_alternativa_endpoint(
    client, db
):
    cliente = crear_cliente_para_pedido(
        db,
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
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

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["direccion_entrega"] == "Alta Gracia 123"

    asociacion = db.query(ClienteRestaurante).filter_by(
        cliente_id=cliente.id,
        restaurante_id=1
    ).first()

    assert asociacion.direccion == "Córdoba"


def test_agregar_detalle_endpoint(client, db):
    cliente = crear_cliente_para_pedido(db,
nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)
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
    cliente = crear_cliente_para_pedido(db,
nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)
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
    cliente = crear_cliente_para_pedido(db,
nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)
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


def test_obtener_pedido_endpoint(client, db):
    cliente = crear_cliente_para_pedido(db,
nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    respuesta_creacion = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "retiro"
        }
    )

    pedido_id = respuesta_creacion.json()["id"]

    respuesta = client.get(f"/pedidos/{pedido_id}")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["id"] == pedido_id
    assert datos["cliente_id"] == cliente.id
    assert datos["estado"] == "pendiente"
    assert datos["tipo_entrega"] == "retiro"
    assert datos["total"] == 0
    assert datos["detalles"] == []


def test_obtener_pedido_inexistente_endpoint(client):
    respuesta = client.get("/pedidos/9999")

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "Pedido no encontrado"


def test_listar_pedidos_endpoint(client, db):
    cliente = crear_cliente_para_pedido(db,
nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    respuesta_creacion = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "retiro"
        }
    )

    respuesta = client.get("/pedidos/")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert len(datos) == 1
    assert datos[0]["id"] == respuesta_creacion.json()["id"]
    assert datos[0]["cliente_id"] == cliente.id


def test_listar_pedidos_vacio_endpoint(client):
    respuesta = client.get("/pedidos/")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_listar_pedidos_filtrados_por_estado_endpoint(client, db):
    cliente = crear_cliente_para_pedido(db,
nombre="Cliente de prueba",
        telefono="3511111111",
        direccion="Calle de prueba 123"
    )
    db.add(cliente)
    db.flush()

    db.flush()

    db.add_all([
        Pedido(
            cliente_id=cliente.id,
            restaurante_id=1,
            tipo_entrega="retiro",
            estado="pendiente",
            total=0
        ),
        Pedido(
            cliente_id=cliente.id,
            restaurante_id=1,
            tipo_entrega="retiro",
            estado="confirmado",
            total=0
        )
    ])
    db.flush()

    response = client.get("/pedidos/?estado=pendiente")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["estado"] == "pendiente"


def test_listar_pedidos_estado_invalido_endpoint(client):
    response = client.get("/pedidos/?estado=invalido")

    assert response.status_code == 422
    assert response.json()["detail"] == "Estado de pedido inválido"


def crear_pedido_para_test(client, db):
    cliente = crear_cliente_para_pedido(db,
nombre="Cliente de prueba",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    respuesta = client.post(
        "/pedidos/",
        json={
            "cliente_id": cliente.id,
            "tipo_entrega": "delivery",
            "direccion_entrega": "Córdoba 123"
        }
    )

    return respuesta


def test_cambiar_estado_pedido_endpoint(client, db):
    pedido = crear_pedido_para_test(client, db)
    pedido_id = pedido.json()["id"]

    respuesta = client.patch(
        f"/pedidos/{pedido_id}/estado",
        json={"nuevo_estado": "confirmado"}
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "confirmado"


def test_cambiar_estado_transicion_invalida_endpoint(client, db):
    pedido = crear_pedido_para_test(client, db)
    pedido_id = pedido.json()["id"]

    respuesta = client.patch(
        f"/pedidos/{pedido_id}/estado",
        json={"nuevo_estado": "entregado"}
    )

    assert respuesta.status_code == 404


def test_cambiar_estado_valor_invalido_endpoint(client, db):
    pedido = crear_pedido_para_test(client, db)
    pedido_id = pedido.json()["id"]

    respuesta = client.patch(
        f"/pedidos/{pedido_id}/estado",
        json={"nuevo_estado": "volando"}
    )

    assert respuesta.status_code == 422


def test_cambiar_estado_pedido_inexistente_endpoint(client):
    respuesta = client.patch(
        "/pedidos/99999/estado",
        json={"nuevo_estado": "confirmado"}
    )

    assert respuesta.status_code == 404


def test_obtener_historial_pedido_endpoint(client, db):
    pedido = crear_pedido_para_test(client, db)
    pedido_id = pedido.json()["id"]

    respuesta = client.get(
        f"/pedidos/{pedido_id}/historial"
    )

    assert respuesta.status_code == 200

    historial = respuesta.json()

    assert len(historial) == 1
    assert historial[0]["estado_anterior"] is None
    assert historial[0]["estado_nuevo"] == "pendiente"
    assert "fecha_cambio" in historial[0]


def test_obtener_historial_con_cambio_estado_endpoint(client, db):
    pedido = crear_pedido_para_test(client, db)
    pedido_id = pedido.json()["id"]

    client.patch(
        f"/pedidos/{pedido_id}/estado",
        json={"nuevo_estado": "confirmado"}
    )

    respuesta = client.get(
        f"/pedidos/{pedido_id}/historial"
    )

    assert respuesta.status_code == 200

    historial = respuesta.json()

    assert len(historial) == 2

    assert historial[0]["estado_anterior"] is None
    assert historial[0]["estado_nuevo"] == "pendiente"

    assert historial[1]["estado_anterior"] == "pendiente"
    assert historial[1]["estado_nuevo"] == "confirmado"


def test_obtener_historial_pedido_inexistente_endpoint(client):
    respuesta = client.get(
        "/pedidos/99999/historial"
    )

    assert respuesta.status_code == 404


def test_obtener_historial_otro_restaurante_endpoint(client, db):
    restaurante = Restaurante(
        id=2,
        nombre="Otro restaurante",
        telefono="3511111111",
        direccion="Otra dirección",
        activo=True
    )

    db.add(restaurante)
    db.flush()

    cliente = crear_cliente_para_pedido(db,
        asociar=False,
        restaurante_id=2,
nombre="Cliente de otro restaurante",
        telefono="3512222222",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.flush()

    asociar_cliente_restaurante(db, cliente.id, 2, "Direccion de prueba")

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=2,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.flush()

    respuesta = client.get(
        f"/pedidos/{pedido.id}/historial"
    )

    assert respuesta.status_code == 404


def crear_pedido_con_solicitud_pendiente(client, db):
    respuesta = crear_pedido_para_test(client, db)
    pedido_id = respuesta.json()["id"]

    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id
    ).first()

    pedido.estado = "confirmado"
    pedido.solicitud_cancelacion = "pendiente"

    db.flush()

    return pedido_id


def test_resolver_solicitud_cancelacion_aceptada_endpoint(client, db):
    pedido_id = crear_pedido_con_solicitud_pendiente(client, db)

    respuesta = client.patch(
        f"/pedidos/{pedido_id}/solicitud-cancelacion",
        json={
            "decision": "aceptada",
            "motivo": "No hay disponibilidad."
        }
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["estado"] == "cancelado"


def test_resolver_solicitud_cancelacion_rechazada_endpoint(client, db):
    pedido_id = crear_pedido_con_solicitud_pendiente(client, db)

    respuesta = client.patch(
        f"/pedidos/{pedido_id}/solicitud-cancelacion",
        json={
            "decision": "rechazada",
            "motivo": "El pedido ya está en preparación."
        }
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["estado"] == "confirmado"


def test_resolver_solicitud_cancelacion_decision_invalida_endpoint(
    client, db
):
    pedido_id = crear_pedido_con_solicitud_pendiente(client, db)

    respuesta = client.patch(
        f"/pedidos/{pedido_id}/solicitud-cancelacion",
        json={
            "decision": "otra",
            "motivo": "Motivo de prueba."
        }
    )

    assert respuesta.status_code == 422


def test_resolver_solicitud_cancelacion_motivo_vacio_endpoint(
    client, db
):
    pedido_id = crear_pedido_con_solicitud_pendiente(client, db)

    respuesta = client.patch(
        f"/pedidos/{pedido_id}/solicitud-cancelacion",
        json={
            "decision": "rechazada",
            "motivo": "   "
        }
    )

    assert respuesta.status_code == 422


def test_resolver_solicitud_cancelacion_pedido_inexistente_endpoint(
    client
):
    respuesta = client.patch(
        "/pedidos/99999/solicitud-cancelacion",
        json={
            "decision": "aceptada",
            "motivo": "Motivo de prueba."
        }
    )

    assert respuesta.status_code == 404
