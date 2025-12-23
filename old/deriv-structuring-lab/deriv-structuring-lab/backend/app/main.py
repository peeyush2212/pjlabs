from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db import Base, engine
from app.routers import macro, pricing, runs


def create_app() -> FastAPI:
    app = FastAPI(title=settings.APP_NAME)

    # CORS for local dev and deployed frontends
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def _startup():
        # Simple approach for MVP: create tables if they don't exist.
        Base.metadata.create_all(bind=engine)

    @app.get("/health")
    def health():
        return {"status": "ok", "env": settings.ENV}

    app.include_router(pricing.router)
    app.include_router(runs.router)
    app.include_router(macro.router)

    return app


app = create_app()
