"""
Extract route — orchestrates the full audio processing pipeline.

Pipeline
--------
Audio upload → WAV conversion → Whisper transcription
→ LSTM segmentation → LLM extraction → JSON response

PII POLICY:
- Transcript, conversation, and extraction JSON are NEVER logged.
- Only metadata (filename, char counts, step timing) is logged.
"""
from __future__ import annotations

from fastapi import APIRouter, File, Request, UploadFile

from app.core.config import MAX_UPLOAD_BYTES, MAX_UPLOAD_MB
from app.schemas.error import APIError, ErrorCode
from app.services.llm.factory import get_llm_provider
from app.services.segmentation.loader import (
    get_label_encoder,
    get_lstm_model,
    get_tokenizer,
    is_loaded,
)
from app.services.segmentation.service import segment_conversation
from app.services.transcription.service import transcribe
from app.utils.file_handler import save_extraction, save_transcript, save_upload
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["extract"])

_ALLOWED_EXTENSIONS = (
    ".wav", ".mp3", ".m4a", ".flac", ".ogg", ".webm", ".mp4", ".mpeg"
)


@router.post("/extract")
async def extract(request: Request, audio: UploadFile = File(...)):
    """
    Accept an audio file, run the full pipeline, return structured clinical JSON.

    Steps
    -----
    1.  Validate file extension
    2.  Check upload size (Content-Length header + post-read guard)
    3.  Save upload — convert non-WAV formats to 16 kHz mono WAV
    4.  Ensure LSTM components are loaded
    5.  Whisper transcription
    6.  LSTM speaker segmentation  (writes data/segmented/)
    7.  LLM clinical extraction    (Pydantic-validated)
    8.  Persist extraction JSON    (writes data/outputs/)
    9.  Return result

    Error responses follow the ErrorResponse schema:
        { "detail": "...", "code": "ERROR_CODE" }
    """
    rid = getattr(request.state, "request_id", "-")

    # ── 1. Validate extension ──────────────────────────────────────────────
    filename = audio.filename or ""
    if not filename.lower().endswith(_ALLOWED_EXTENSIONS):
        raise APIError(
            400,
            f"Unsupported file type. Allowed: {', '.join(_ALLOWED_EXTENSIONS)}",
            ErrorCode.FILE_TYPE_INVALID,
        )

    # ── 2. Upload size guard ───────────────────────────────────────────────
    # Check Content-Length header first (fast, no I/O)
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > MAX_UPLOAD_BYTES:
        raise APIError(
            413,
            f"File exceeds maximum allowed size of {MAX_UPLOAD_MB} MB.",
            ErrorCode.FILE_TOO_LARGE,
        )

    # ── 3. Read & save upload ──────────────────────────────────────────────
    try:
        content = await audio.read()
    except Exception:
        logger.exception("Failed to read upload | file=%s | rid=%s", filename, rid)
        raise APIError(400, "Failed to read uploaded file.", ErrorCode.FILE_READ_ERROR)

    # Post-read size guard (Content-Length may be absent/spoofed)
    if len(content) > MAX_UPLOAD_BYTES:
        raise APIError(
            413,
            f"File exceeds maximum allowed size of {MAX_UPLOAD_MB} MB.",
            ErrorCode.FILE_TOO_LARGE,
        )

    try:
        audio_path = save_upload(content, filename)
    except Exception:
        logger.exception("Failed to save upload | file=%s | rid=%s", filename, rid)
        raise APIError(500, "Failed to save uploaded file.", ErrorCode.FILE_SAVE_ERROR)

    logger.info("Upload accepted | file=%s | size_bytes=%d | rid=%s",
                audio_path.name, len(content), rid)

    # ── 4. Ensure LSTM loaded ──────────────────────────────────────────────
    try:
        if not is_loaded():
            get_lstm_model()
            get_tokenizer()
            get_label_encoder()
    except FileNotFoundError as e:
        logger.warning("LSTM unavailable | rid=%s | reason=%s", rid, e)
        raise APIError(503, "LSTM model files not available.", ErrorCode.LSTM_UNAVAILABLE)

    # ── 5. Transcription ───────────────────────────────────────────────────
    try:
        transcript = transcribe(str(audio_path))
    except Exception:
        logger.exception("Transcription failed | file=%s | rid=%s", audio_path.name, rid)
        raise APIError(500, "Audio transcription failed.", ErrorCode.TRANSCRIPTION_FAILED)

    if not transcript.strip():
        logger.warning("Empty transcript | file=%s | rid=%s", audio_path.name, rid)
        raise APIError(422, "No speech detected in audio.", ErrorCode.EMPTY_TRANSCRIPT)

    # PII-safe: log char count only, never the transcript text
    logger.info("Transcript ready | chars=%d | rid=%s", len(transcript), rid)
    save_transcript(transcript, audio_path.stem)

    # ── 6. Segmentation ────────────────────────────────────────────────────
    try:
        conversation = segment_conversation(transcript, file_stem=audio_path.stem)
    except Exception:
        logger.exception("Segmentation failed | file=%s | rid=%s", audio_path.name, rid)
        raise APIError(500, "Speaker segmentation failed.", ErrorCode.SEGMENTATION_FAILED)

    logger.info("Segmentation complete | segments_chars=%d | rid=%s", len(conversation), rid)

    # ── 7. LLM extraction ──────────────────────────────────────────────────
    try:
        llm = get_llm_provider()
        result = llm.extract(conversation)
    except ValueError as e:
        logger.warning("LLM extraction validation error | rid=%s", rid)
        raise APIError(422, str(e), ErrorCode.LLM_EXTRACTION_ERROR)
    except RuntimeError as e:
        logger.warning("LLM request error | rid=%s", rid)
        raise APIError(502, "LLM request failed.", ErrorCode.LLM_REQUEST_FAILED)

    # ── 8. Persist output ──────────────────────────────────────────────────
    out_path = None
    try:
        out_path = save_extraction(result, audio_path.stem)
        logger.info("Extraction saved | file=%s | rid=%s", out_path.name, rid)
    except Exception:
        logger.exception("Failed to save extraction | rid=%s", rid)

    # ── 9. Return ──────────────────────────────────────────────────────────
    return {
        "status": "ok",
        "file_path": str(out_path) if out_path else None,
        "result": result,
    }
