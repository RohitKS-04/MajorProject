"""
Model status — reports whether LSTM components are loaded and ready.
"""
from fastapi import APIRouter

from app.services.segmentation.loader import is_loaded

router = APIRouter(tags=["models"])


@router.get("/model-status")
def model_status():
    """Return LSTM model readiness."""
    loaded = is_loaded()
    return {"model_loaded": loaded, "message": "ready" if loaded else "not loaded"}
