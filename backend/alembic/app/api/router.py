from fastapi import APIRouter

from app.api.routes.auth import router as auth_router
from app.api.routes.citizens import router as citizens_router
from app.api.routes.health import router as health_router
from app.api.routes.regions import router as regions_router
from app.api.routes.users import router as users_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["Tizim holati"])
api_router.include_router(auth_router, tags=["Autentifikatsiya"])
api_router.include_router(users_router, tags=["Xodimlar"])
api_router.include_router(citizens_router, tags=["Fuqarolar"])
api_router.include_router(regions_router, tags=["Hududlar"])
