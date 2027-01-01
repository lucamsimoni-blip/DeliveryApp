from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship

from app.database import Base


class Restaurante(Base):
    __tablename__ = "restaurantes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(30), nullable=False)
    direccion = Column(String(255), nullable=False)
    activo = Column(Boolean, default=True, nullable=False)

    productos = relationship(
        "Producto",
        back_populates="restaurante",
    )
    relaciones_clientes = relationship(
        "ClienteRestaurante",
        back_populates="restaurante",
    )
    pedidos = relationship(
        "Pedido",
        back_populates="restaurante",
    )
