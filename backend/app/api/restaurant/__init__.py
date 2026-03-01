from fastapi import APIRouter

from app.api.restaurant import auth, staff, admin, events

router = APIRouter()
router.include_router(auth.router)
router.include_router(staff.router)
router.include_router(admin.router)
router.include_router(events.router)
