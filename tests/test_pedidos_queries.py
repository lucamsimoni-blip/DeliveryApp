from app.models.cliente import Cliente
from app.models.pedido import Pedido
from app.models.restaurante import Restaurante
from app.services.cliente_service import asociar_cliente_restaurante
from app.services.pedido_service import obtener_pedido, listar_pedidos
from tests.conftest import db



def test_obtener_pedido_por_id(db):
    from app.services.pedido_service import obtener_pedido

    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = obtener_pedido(
        db,
        pedido.id,
        restaurante_id=1
    )

    assert resultado is not None
    assert resultado.id == pedido.id
    assert resultado.cliente_id == cliente.id


def test_obtener_pedido_de_otro_restaurante_retorna_none(db):
    from app.services.pedido_service import obtener_pedido

    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()
    db.refresh(pedido)

    resultado = obtener_pedido(
        db,
        pedido.id,
        restaurante_id=2
    )

    assert resultado is None


def test_listar_pedidos_por_restaurante(db):
    from app.services.pedido_service import listar_pedidos

    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()

    resultado = listar_pedidos(db, restaurante_id=1)

    assert len(resultado) == 1
    assert resultado[0].id == pedido.id
    assert resultado[0].restaurante_id == 1


def test_listar_pedidos_excluye_otros_restaurantes(db):
    from app.services.pedido_service import listar_pedidos

    cliente = Cliente(
        nombre="Juan Pérez",
        telefono="3511234567",
        direccion="Córdoba"
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    asociar_cliente_restaurante(db, cliente.id, 1)

    pedido = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add(pedido)
    db.commit()

    resultado = listar_pedidos(db, restaurante_id=2)

    assert len(resultado) == 0


def test_listar_pedidos_filtrados_por_estado(db):
    from app.services.pedido_service import listar_pedidos

    cliente = Cliente(
        nombre="Cliente de prueba",
        telefono="3511111111",
        direccion="Calle Falsa 123"
    )
    db.add(cliente)
    db.flush()

    cliente.restaurantes.append(
        db.query(Restaurante).filter_by(id=1).first()
    )
    db.flush()

    pedido_pendiente = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    pedido_confirmado = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="confirmado",
        total=0
    )

    db.add_all([pedido_pendiente, pedido_confirmado])
    db.flush()

    resultado = listar_pedidos(
        db,
        restaurante_id=1,
        estado="pendiente"
    )

    assert len(resultado) == 1
    assert resultado[0].estado == "pendiente"


def test_listar_pedidos_cancelados(db):
    from app.services.pedido_service import listar_pedidos

    cliente = Cliente(
        nombre="Cliente de prueba",
        telefono="3511111111",
            direccion="Calle de prueba 123"
    )
    db.add(cliente)
    db.flush()

    cliente.restaurantes.append(
        db.query(Restaurante).filter_by(id=1).first()
    )
    db.flush()

    pedido_cancelado = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="cancelado",
        total=0
    )

    pedido_pendiente = Pedido(
        cliente_id=cliente.id,
        restaurante_id=1,
        tipo_entrega="retiro",
        estado="pendiente",
        total=0
    )

    db.add_all([pedido_cancelado, pedido_pendiente])
    db.flush()

    resultado = listar_pedidos(
        db,
        restaurante_id=1,
        estado="cancelado"
    )

    assert len(resultado) == 1
    assert resultado[0].estado == "cancelado"
