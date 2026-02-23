"""
Structured error response models and custom APIError exception.

Using a custom exception (APIError) instead of plain HTTPException allows
us to attach a machine-readable error code alongside the human-readable
detail — without nesting {"detail": {"detail": ...}}.
"""
from __future__ import annotations

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """Standard error envelope returned by all API error responses."""
    detail: str
    code: str


class APIError(Exception):
    """
    Raise this inside routes instead of HTTPException.
    The registered exception handler converts it to an ErrorResponse JSON
    with the correct HTTP status code.

    Usage::

        raise APIError(400, "Invalid file type", "FILE_TYPE_INVALID")
    """
    def __init__(self, status_code: int, detail: str, code: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail
        self.code = code


# ---------------------------------------------------------------------------
# Canonical error codes (kept here so routes import from one place)
# ---------------------------------------------------------------------------
class ErrorCode:
    FILE_TYPE_INVALID = "FILE_TYPE_INVALID"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    FILE_READ_ERROR = "FILE_READ_ERROR"
    FILE_SAVE_ERROR = "FILE_SAVE_ERROR"
    LSTM_UNAVAILABLE = "LSTM_UNAVAILABLE"
    TRANSCRIPTION_FAILED = "TRANSCRIPTION_FAILED"
    EMPTY_TRANSCRIPT = "EMPTY_TRANSCRIPT"
    SEGMENTATION_FAILED = "SEGMENTATION_FAILED"
    LLM_EXTRACTION_ERROR = "LLM_EXTRACTION_ERROR"
    LLM_REQUEST_FAILED = "LLM_REQUEST_FAILED"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    INTERNAL_ERROR = "INTERNAL_ERROR"
