from __future__ import annotations

from fastapi import APIRouter

from app.api.endpoints.health import router as health_router
from app.api.endpoints.pricing import router as pricing_router

router = APIRouter()

router.include_router(health_router)
router.include_router(pricing_router)
