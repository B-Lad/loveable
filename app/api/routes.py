from fastapi import APIRouter
from app.api.emergency import router as emergency_router
from app.api.admin import router as admin_router
router = APIRouter()
router.include_router(emergency_router, prefix="/emergency")
router.include_router(admin_router, prefix="/admin")
