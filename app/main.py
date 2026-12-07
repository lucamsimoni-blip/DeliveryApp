from fastapi import FastAPI

from app.database import engine, Base
from app.models import producto
from app.models import cliente
from app.api.productos import router as productos_router
from app.api.clientes import router as clientes_router

# Crear las tablas en PostgreSQL
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Delivery API",
    description="API para gestionar pedidos de restaurantes",
    version="1.0.0"
)


app.include_router(productos_router)
app.include_router(clientes_router)

@app.get("/")
def inicio():
    return {
        "mensaje": "Bienvenido a Delivery API",
        "estado": "Funcionando correctamente"
    }