from fastapi import APIRouter

from app.api.client import menu, orders, table_sessions, billing, events

router = APIRouter()
router.include_router(menu.router)
router.include_router(orders.router)
router.include_router(table_sessions.router)
router.include_router(billing.router)
router.include_router(events.router)
