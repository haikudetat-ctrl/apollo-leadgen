from __future__ import annotations

from fastapi import APIRouter

from app.api.routes.followups import router as followups_router
from app.api.routes.health import router as health_router
from app.api.routes.jobs import router as jobs_router
from app.api.routes.leads import router as leads_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(leads_router)
api_router.include_router(followups_router)
api_router.include_router(jobs_router)
