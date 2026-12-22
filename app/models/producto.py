from sqlalchemy import Boolean, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)

    restaurante_id = Column(
        Integer,
        ForeignKey("restaurantes.id"),
        nullable=False
    )

    nombre = Column(String(100), nullable=False)
    descripcion = Column(String(255), nullable=True)
    precio = Column(Float, nullable=False)
    disponible = Column(Boolean, default=True)
    
    restaurante = relationship(
        "Restaurante",
        back_populates="productos"
    )
    
    detalles_pedido = relationship(
        "DetallePedido",
        back_populates="producto"
    )