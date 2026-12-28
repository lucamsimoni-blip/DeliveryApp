
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime,
    CheckConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Pedido(Base):
    __tablename__ = "pedidos"

    __table_args__ = (
        CheckConstraint(
            "total >= 0",
            name="ck_pedido_total_no_negativo"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    cliente_id = Column(
        Integer,
        ForeignKey("clientes.id"),
        nullable=False
    )

    restaurante_id = Column(
        Integer,
        ForeignKey("restaurantes.id"),
        nullable=False
    )

    fecha = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    estado = Column(
        String(30),
        default="pendiente",
        nullable=False
    )

    cancelado_por = Column(
        String(20),
        nullable=True
    )

    motivo_cancelacion = Column(
        String(255),
        nullable=True
    )

    fecha_cancelacion = Column(
        DateTime(timezone=True),
        nullable=True
    )

    solicitud_cancelacion = Column(
        String(20),
        nullable=True
    )

    tipo_entrega = Column(
        String(20),
        nullable=False
    )

    direccion_entrega = Column(
        String(255),
        nullable=True
    )

    total = Column(
        Float,
        nullable=False,
        default=0
    )

    cliente = relationship(
        "Cliente",
        back_populates="pedidos"
    )

    restaurante = relationship(
        "Restaurante",
        back_populates="pedidos"
    )

    detalles = relationship(
        "DetallePedido",
        back_populates="pedido",
        cascade="all, delete-orphan"
    )

    historial = relationship(
        "HistorialPedido",
        back_populates="pedido",
        cascade="all, delete-orphan",
        order_by="HistorialPedido.fecha_cambio"
    )
