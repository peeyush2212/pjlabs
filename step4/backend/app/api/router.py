from fastapi import APIRouter

from app.api.endpoints import batch, pricing, runs, scenario

api_router = APIRouter()

api_router.include_router(pricing.router, prefix="/v1/pricing", tags=["pricing"])
api_router.include_router(scenario.router, prefix="/v1/scenario", tags=["scenario"])
api_router.include_router(batch.router, prefix="/v1/batch", tags=["batch"])
api_router.include_router(runs.router, prefix="/v1/runs", tags=["runs"])
