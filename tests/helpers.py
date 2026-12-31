from app.models.cliente import Cliente, ClienteRestaurante


def crear_cliente_para_pedido(
    db,
    *,
    nombre: str,
    telefono: str,
    direccion: str,
    restaurante_id: int = 1,
    asociar: bool = True,
):
    cliente = Cliente(nombre=nombre, telefono=telefono)
    db.add(cliente)
    db.flush()

    if asociar:
        db.add(
            ClienteRestaurante(
                cliente_id=cliente.id,
                restaurante_id=restaurante_id,
                direccion=direccion,
            )
        )
        db.flush()

    return cliente
