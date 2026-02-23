"""
Health check — extended liveness and readiness status.
"""
from __future__ import annotations

from fastapi import APIRouter

from app.core.config import LLM_PROVIDER
from app.services.transcription.service import is_whisper_loaded
from app.services.segmentation.loader import is_loaded as is_lstm_loaded

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    """
    Return service liveness + component readiness.

    Response schema
    ---------------
    {
        "status":         "ok",
        "whisper_loaded": bool,
        "lstm_loaded":    bool,
        "llm_provider":   str
    }
    """
    return {
        "status": "ok",
        "whisper_loaded": is_whisper_loaded(),
        "lstm_loaded": is_lstm_loaded(),
        "llm_provider": LLM_PROVIDER,
    }
