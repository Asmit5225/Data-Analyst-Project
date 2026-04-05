"""
Nassau Candy — FastAPI application entry point.
"""
from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.core.config import get_settings
from backend.api.routes import (
    meta,
    overview,
    products,
    divisions,
    pareto,
    cost_diagnostics,
    analytics,
)

settings = get_settings()
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.app.name,
    version=settings.app.version,
    description=settings.app.description,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors.origins,
    allow_credentials=settings.cors.allow_credentials,
    allow_methods=settings.cors.allow_methods,
    allow_headers=settings.cors.allow_headers,
)


# ---------------------------------------------------------------------------
# Global exception handler
# ---------------------------------------------------------------------------

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url)
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": str(exc), "data": None},
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

KPI_PREFIX = "/api/kpi"

app.include_router(meta.router, prefix="/api")
app.include_router(overview.router, prefix=KPI_PREFIX)
app.include_router(products.router, prefix=KPI_PREFIX)
app.include_router(divisions.router, prefix=KPI_PREFIX)
app.include_router(pareto.router, prefix=KPI_PREFIX)
app.include_router(cost_diagnostics.router, prefix=KPI_PREFIX)
app.include_router(analytics.trend_router, prefix=KPI_PREFIX)
app.include_router(analytics.volatility_router, prefix=KPI_PREFIX)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "app": settings.app.name, "version": settings.app.version}


# ---------------------------------------------------------------------------
# Dev server
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=settings.app.debug,
    )
