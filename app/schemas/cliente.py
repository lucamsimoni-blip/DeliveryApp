from pydantic import BaseModel, Field, ConfigDict, field_validator


def _normalizar_dni(valor):
    if valor is None:
        return None
    digitos = "".join(caracter for caracter in str(valor) if caracter.isdigit())
    return digitos or None


class ClienteCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    telefono: str = Field(min_length=6, max_length=30)
    dni: str | None = Field(default=None, max_length=20)

    @field_validator("dni", mode="before")
    @classmethod
    def normalizar_dni(cls, valor):
        return _normalizar_dni(valor)


class ClienteUpdate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    telefono: str = Field(min_length=6, max_length=30)
    dni: str | None = Field(default=None, max_length=20)

    @field_validator("dni", mode="before")
    @classmethod
    def normalizar_dni(cls, valor):
        return _normalizar_dni(valor)


class ClienteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    telefono: str
    dni: str | None


class ClienteRestauranteCreate(BaseModel):
    direccion: str = Field(min_length=5, max_length=255)
    preferencias: str | None = None


class ClienteRestauranteUpdate(BaseModel):
    direccion: str = Field(min_length=5, max_length=255)
    preferencias: str | None = None


class ClienteRestauranteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    cliente_id: int
    restaurante_id: int
    direccion: str
    preferencias: str | None


class ClienteRestauranteDetalleResponse(ClienteRestauranteResponse):
    cliente: ClienteResponse
