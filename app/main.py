from fastapi import FastAPI

from app.models import Cliente, Producto, Restaurante
from app.api.productos import router as productos_router
from app.api.clientes import router as clientes_router
from app.api.pedidos import router as pedidos_router



app = FastAPI(
    title="Delivery API",
    description="API para gestionar pedidos de restaurantes",
    version="1.0.0"
)


app.include_router(productos_router)
app.include_router(clientes_router)
app.include_router(pedidos_router)
@app.get("/")
def inicio():
    return {
        "mensaje": "Bienvenido a Delivery API",
        "estado": "Funcionando correctamente"
    }