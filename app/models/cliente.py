
from sqlalchemy import Column, Integer, String, Table, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.database import Base


clientes_restaurantes = Table(
    "clientes_restaurantes",
    Base.metadata,

    Column(
        "cliente_id",
        Integer,
        ForeignKey("clientes.id", ondelete="CASCADE"),
        primary_key=True
    ),

    Column(
        "restaurante_id",
        Integer,
        ForeignKey("restaurantes.id", ondelete="CASCADE"),
        primary_key=True
    )
)


Index(
    "idx_clientes_restaurantes_restaurante",
    clientes_restaurantes.c.restaurante_id
)


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(30), nullable=False)
    direccion = Column(String(255), nullable=False)

    restaurantes = relationship(
        "Restaurante",
        secondary=clientes_restaurantes,
        back_populates="clientes"
    )

    pedidos = relationship(
        "Pedido",
        back_populates="cliente"
    )
