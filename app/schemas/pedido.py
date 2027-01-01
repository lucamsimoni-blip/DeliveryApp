from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    model_validator
)


class DetallePedidoCreate(BaseModel):
    producto_id: int = Field(gt=0)
    cantidad: int = Field(gt=0)



class DetallePedidoUpdate(BaseModel):
    cantidad: int = Field(gt=0)


class DetallePedidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    producto_id: int
    nombre_producto: str
    cantidad: int
    precio_unitario: float
    subtotal: float


class PedidoCreate(BaseModel):
    cliente_id: int = Field(gt=0)
    tipo_entrega: Literal["delivery", "retiro"]
    direccion_entrega: str | None = None

    @model_validator(mode="after")
    def validar_direccion(self):
        if self.tipo_entrega == "delivery":
            if self.direccion_entrega is not None:
                self.direccion_entrega = self.direccion_entrega.strip()

                if not self.direccion_entrega:
                    raise ValueError(
                        "La dirección no puede estar vacía"
                    )

        if self.tipo_entrega == "retiro":
            self.direccion_entrega = None

        return self

class PedidoEstadoUpdate(BaseModel):
    nuevo_estado: Literal[
        "pendiente",
        "confirmado",
        "preparando",
        "listo",
        "en_camino",
        "entregado",
        "cancelado"
    ]

class PedidoSolicitudCancelacionUpdate(BaseModel):
    decision: Literal["aceptada", "rechazada"]
    motivo: str = Field(min_length=1, max_length=255)

    @model_validator(mode="after")
    def validar_motivo(self):
        self.motivo = self.motivo.strip()

        if not self.motivo:
            raise ValueError(
                "El motivo es obligatorio"
            )

        return self

class PedidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cliente_id: int
    fecha: datetime
    estado: str
    tipo_entrega: str
    direccion_entrega: str | None
    total: float
    detalles: list[DetallePedidoResponse]


class HistorialPedidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tipo_evento: str
    estado_anterior: str | None
    estado_nuevo: str | None
    detalle: str | None
    fecha_cambio: datetime