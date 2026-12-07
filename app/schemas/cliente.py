from pydantic import BaseModel, Field, ConfigDict


class ClienteCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    telefono: str = Field(min_length=6, max_length=30)
    direccion: str = Field(min_length=5, max_length=255)


class ClienteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    telefono: str
    direccion: str
    
class ClienteUpdate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    telefono: str = Field(min_length=6, max_length=30)
    direccion: str = Field(min_length=5, max_length=255)