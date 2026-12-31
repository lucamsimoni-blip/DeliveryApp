from sqlalchemy import Column, Integer, String, Text, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.database import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(30), nullable=False)
    dni = Column(String(20), nullable=True, unique=True)

    relaciones_restaurantes = relationship(
        "ClienteRestaurante",
        back_populates="cliente",
        cascade="all, delete-orphan",
    )

    pedidos = relationship(
        "Pedido",
        back_populates="cliente",
    )


class ClienteRestaurante(Base):
    __tablename__ = "clientes_restaurantes"

    cliente_id = Column(
        Integer,
        ForeignKey("clientes.id", ondelete="CASCADE"),
        primary_key=True,
    )
    restaurante_id = Column(
        Integer,
        ForeignKey("restaurantes.id", ondelete="CASCADE"),
        primary_key=True,
    )

    direccion = Column(String(255), nullable=False)
    preferencias = Column(Text, nullable=True)

    cliente = relationship(
        "Cliente",
        back_populates="relaciones_restaurantes",
    )
    restaurante = relationship(
        "Restaurante",
        back_populates="relaciones_clientes",
    )

    __table_args__ = (
        Index("idx_clientes_restaurantes_restaurante", "restaurante_id"),
    )
