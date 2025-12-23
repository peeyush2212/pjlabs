from fastapi import APIRouter

from app.api.endpoints import pricing

api_router = APIRouter()

api_router.include_router(pricing.router, prefix="/v1/pricing", tags=["pricing"])
