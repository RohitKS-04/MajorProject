"""
Medical Project API — application entry point.

The backend runs ONLY inside Docker (via uvicorn).
It is never deployed to Modal.
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv

# Load .env if present (useful for local dev outside Docker).
# In Docker, env vars are injected via docker-compose / --env-file.
_env_file = Path(__file__).resolve().parent.parent / ".env"
if _env_file.exists():
    load_dotenv(_env_file)

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import CORS_ORIGINS, ensure_dirs, LLM_PROVIDER
from app.api.routes import health, model_status, extract
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.schemas.error import APIError, ErrorResponse
from app.utils.logger import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Startup / shutdown lifecycle
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ─────────────────────────────────────────────────────────────
    ensure_dirs()
    logger.info("Data directories ready")

    # Preload LSTM (skip gracefully if model files are not yet mounted)
    try:
        from app.services.segmentation.loader import load_all
        load_all()
        logger.info("LSTM model preloaded")
    except Exception as e:
        logger.warning("LSTM preload skipped: %s", e)

    # Preload local Whisper — only if WHISPER_PROVIDER=local
    # Modal Whisper is loaded on the remote container, never here.
    whisper_provider = os.getenv("WHISPER_PROVIDER", "local")
    if whisper_provider == "local":
        try:
            from app.services.transcription.service import get_whisper_model
            get_whisper_model()
            logger.info("Local Whisper model preloaded")
        except Exception as e:
            logger.warning("Whisper preload skipped: %s", e)
    else:
        logger.info("WHISPER_PROVIDER=%s — skipping local Whisper preload", whisper_provider)

    logger.info("LLM_PROVIDER=%s", LLM_PROVIDER)

    yield
    # ── Shutdown ────────────────────────────────────────────────────────────
    logger.info("Application shutdown")


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Medical Project API",
    description="Audio → transcript → clinical extraction",
    version="2.0.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# Exception handlers
# ---------------------------------------------------------------------------
@app.exception_handler(APIError)
async def api_error_handler(request: Request, exc: APIError) -> JSONResponse:
    """Convert APIError into a structured ErrorResponse."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(detail=exc.detail, code=exc.code).model_dump(),
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all for unhandled exceptions — never expose internal details."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            detail="An unexpected internal error occurred.",
            code="INTERNAL_ERROR",
        ).model_dump(),
    )


# ---------------------------------------------------------------------------
# Middleware (applied in reverse registration order — last added runs first)
# ---------------------------------------------------------------------------
app.add_middleware(RateLimitMiddleware)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(health.router)
app.include_router(model_status.router)
app.include_router(extract.router)
