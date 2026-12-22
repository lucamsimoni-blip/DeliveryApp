from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship

from app.database import Base
from app.models.cliente import clientes_restaurantes


class Restaurante(Base):
    __tablename__ = "restaurantes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(30), nullable=False)
    direccion = Column(String(255), nullable=False)
    activo = Column(Boolean, default=True, nullable=False)

    productos = relationship(
        "Producto",
        back_populates="restaurante"
    )

    clientes = relationship(
        "Cliente",
        secondary=clientes_restaurantes,
        back_populates="restaurantes"
    )
    
    pedidos = relationship(
        "Pedido",
        back_populates="restaurante"
    )