
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func


from app.database import Base


class HistorialPedido(Base):
    __tablename__ = "historial_pedidos"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    pedido_id = Column(
        Integer,
        ForeignKey("pedidos.id"),
        nullable=False
    )

    tipo_evento = Column(
        String(30),
        nullable=False,
        default="cambio_estado",
        server_default="cambio_estado"
    )

    estado_anterior = Column(
        String(30),
        nullable=True
    )

    estado_nuevo = Column(
        String(30),
        nullable=True
    )

    detalle = Column(
        String(255),
        nullable=True
    )

    fecha_cambio = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    pedido = relationship(
        "Pedido",
        back_populates="historial"
    )
