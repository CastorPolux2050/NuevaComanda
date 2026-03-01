from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.restaurant import router as restaurant_router
from app.api.client import router as client_router
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    description="API para gestion de restaurantes: pedidos, mesas, cocina, bar y facturacion.",
    version="1.0.0",
    openapi_tags=[
        {"name": "auth", "description": "Autenticacion de staff por sector (PIN + JWT)."},
        {"name": "admin", "description": "Gestion de menu, productos, imagenes y ordenes (solo ADMIN)."},
        {"name": "staff", "description": "Tablero de items por sector, cambio de estado y cierre de mesa."},
        {"name": "menu", "description": "Menu publico para clientes (categorias, productos, variantes)."},
        {"name": "orders", "description": "Creacion y consulta de ordenes desde el cliente."},
        {"name": "table-session", "description": "Sesiones de mesa: apertura, join de clientes, feedback."},
        {"name": "billing", "description": "Division de cuenta y confirmacion de pagos."},
        {"name": "events", "description": "Streams SSE en tiempo real (ordenes, items, sesiones)."},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_origin_regex=settings.cors_allow_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(restaurant_router)
app.include_router(client_router)
