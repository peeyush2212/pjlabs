from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router

app = FastAPI(title="Pricing API", version="0.3.0")

# API routes
app.include_router(api_router, prefix="/api")

# Static UI
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
def home() -> HTMLResponse:
    """Serve the UI."""
    index_path = STATIC_DIR / "index.html"
    return HTMLResponse(index_path.read_text(encoding="utf-8"))


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/{full_path:path}", response_class=HTMLResponse)
def spa_fallback(full_path: str) -> HTMLResponse:
    """Serve the SPA shell for any non-API path.

    This enables direct navigation to paths like /vanilla or /call-spread
    while keeping the backend lightweight.
    """
    # Let FastAPI handle its own special routes.
    if full_path.startswith("api") or full_path.startswith("static"):
        raise HTTPException(status_code=404)

    index_path = STATIC_DIR / "index.html"
    return HTMLResponse(index_path.read_text(encoding="utf-8"))
