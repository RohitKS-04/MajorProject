"""
Whisper-based audio transcription service.

Supports two providers controlled by the WHISPER_PROVIDER env var:
  local  — loads Whisper locally inside Docker (default)
  modal  — delegates to modal_whisper_service.py via Modal SDK

The model (local) is loaded once and cached for the process lifetime.

PII POLICY: This module never logs audio content, transcript text, or
any patient-identifiable data. Only file names and character counts are logged.
"""
from __future__ import annotations

import os
from pathlib import Path

from app.core.config import WHISPER_MODEL_NAME, WHISPER_LANGUAGE
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Provider selection
# ---------------------------------------------------------------------------
WHISPER_PROVIDER: str = os.getenv("WHISPER_PROVIDER", "local")

# ---------------------------------------------------------------------------
# Modal Whisper coordinates (used only when WHISPER_PROVIDER=modal)
# ---------------------------------------------------------------------------
_MODAL_WHISPER_APP_NAME   = os.getenv("MODAL_WHISPER_APP_NAME",   "medical-whisper-service")
_MODAL_WHISPER_CLASS_NAME = os.getenv("MODAL_WHISPER_CLASS_NAME", "MedicalWhisper")
_MODAL_WHISPER_METHOD     = os.getenv("MODAL_WHISPER_METHOD",     "transcribe")

# ---------------------------------------------------------------------------
# Local Whisper singleton
# ---------------------------------------------------------------------------
_whisper_model = None


def get_whisper_model():
    """Lazy-load local Whisper model once and return the cached instance."""
    global _whisper_model
    if _whisper_model is not None:
        return _whisper_model
    import whisper
    logger.info("Loading local Whisper model: %s", WHISPER_MODEL_NAME)
    _whisper_model = whisper.load_model(WHISPER_MODEL_NAME)
    logger.info("Local Whisper model ready (%s)", WHISPER_MODEL_NAME)
    return _whisper_model


def is_whisper_loaded() -> bool:
    """Return True if the local Whisper model has been loaded into memory."""
    return _whisper_model is not None


# ---------------------------------------------------------------------------
# Modal Whisper singleton
# ---------------------------------------------------------------------------
_modal_whisper_fn = None


def _get_modal_whisper():
    """Lazy-lookup Modal Whisper remote method (cached after first lookup)."""
    global _modal_whisper_fn
    if _modal_whisper_fn is not None:
        return _modal_whisper_fn
    try:
        from modal import Cls
        _cls = Cls.lookup(_MODAL_WHISPER_APP_NAME, _MODAL_WHISPER_CLASS_NAME)
        _modal_whisper_fn = getattr(_cls(), _MODAL_WHISPER_METHOD)
        logger.info(
            "Modal Whisper function resolved | app=%s | class=%s | method=%s",
            _MODAL_WHISPER_APP_NAME, _MODAL_WHISPER_CLASS_NAME, _MODAL_WHISPER_METHOD,
        )
    except Exception as exc:
        logger.error(
            "Failed to lookup Modal Whisper | app=%s | error_type=%s",
            _MODAL_WHISPER_APP_NAME, type(exc).__name__,
        )
        raise RuntimeError("Modal Whisper function lookup failed") from exc
    return _modal_whisper_fn


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def transcribe(audio_path: str | Path) -> str:
    """
    Transcribe audio file to text.

    Routes to local Whisper or Modal Whisper depending on WHISPER_PROVIDER.

    Parameters
    ----------
    audio_path : str | Path
        Path to a WAV or supported audio file (already converted upstream).

    Returns
    -------
    str
        Raw transcript text (stripped). Empty string if Whisper returns nothing.

    PII: Only filename and character count are logged — never the transcript text.
    """
    audio_path = Path(audio_path)

    if WHISPER_PROVIDER == "modal":
        return _transcribe_modal(audio_path)
    else:
        return _transcribe_local(audio_path)


def _transcribe_local(audio_path: Path) -> str:
    """Transcribe using the locally-loaded Whisper model."""
    model = get_whisper_model()
    result = model.transcribe(
        str(audio_path),
        task="transcribe",
        language=WHISPER_LANGUAGE,  # None = auto-detect
    )
    text = (result.get("text") or "").strip()
    logger.info(
        "Local transcription complete | file=%s | chars=%d",
        audio_path.name, len(text),
    )
    return text


def _transcribe_modal(audio_path: Path) -> str:
    """Transcribe by delegating to the Modal Whisper GPU microservice."""
    fn = _get_modal_whisper()
    audio_bytes = audio_path.read_bytes()
    try:
        text: str = fn.remote(audio_bytes, WHISPER_LANGUAGE)
    except Exception as exc:
        logger.error("Modal Whisper invocation failed | error_type=%s", type(exc).__name__)
        raise RuntimeError("Modal Whisper invocation failed") from exc

    text = (text or "").strip()
    logger.info(
        "Modal transcription complete | file=%s | chars=%d",
        audio_path.name, len(text),
    )
    return text
