from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    ForeignKey,
    CheckConstraint
)

from sqlalchemy.orm import relationship

from app.database import Base


class DetallePedido(Base):
    __tablename__ = "detalles_pedido"

    __table_args__ = (
        CheckConstraint(
            "cantidad > 0",
            name="ck_detalle_cantidad_positiva"
        ),
        CheckConstraint(
            "precio_unitario >= 0",
            name="ck_detalle_precio_no_negativo"
        ),
        CheckConstraint(
            "subtotal >= 0",
            name="ck_detalle_subtotal_no_negativo"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    pedido_id = Column(
        Integer,
        ForeignKey("pedidos.id", ondelete="CASCADE"),
        nullable=False
    )

    producto_id = Column(
        Integer,
        ForeignKey("productos.id"),
        nullable=False
    )

    nombre_producto = Column(
        String(100),
        nullable=False
    )

    cantidad = Column(
        Integer,
        nullable=False
    )

    precio_unitario = Column(
        Float,
        nullable=False
    )

    subtotal = Column(
        Float,
        nullable=False
    )

    pedido = relationship(
        "Pedido",
        back_populates="detalles"
    )

    producto = relationship(
        "Producto",
        back_populates="detalles_pedido"
    )
