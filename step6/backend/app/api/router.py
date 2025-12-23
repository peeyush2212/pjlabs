from fastapi import APIRouter

from app.api.endpoints import batch, meta, portfolio, portfolios, pricing, runs, scenario

api_router = APIRouter()

api_router.include_router(pricing.router, prefix="/v1/pricing", tags=["pricing"])
api_router.include_router(scenario.router, prefix="/v1/scenario", tags=["scenario"])
api_router.include_router(portfolio.router, prefix="/v1/portfolio", tags=["portfolio"])
api_router.include_router(portfolios.router, prefix="/v1/portfolios", tags=["portfolios"])
api_router.include_router(meta.router, prefix="/v1/meta", tags=["meta"])
api_router.include_router(batch.router, prefix="/v1/batch", tags=["batch"])
api_router.include_router(runs.router, prefix="/v1/runs", tags=["runs"])
