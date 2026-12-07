from pydantic import BaseModel, Field, ConfigDict


class ProductoCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    descripcion: str | None = Field(default=None, max_length=255)
    precio: float = Field(gt=0)
    disponible: bool = True

class ProductoUpdate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    descripcion: str | None = Field(default=None, max_length=255)
    precio: float = Field(gt=0)
    disponible: bool


class ProductoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    descripcion: str | None
    precio: float
    disponible: bool