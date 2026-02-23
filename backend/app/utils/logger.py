"""
Centralised logging for the application.

Key features
------------
- ContextVar-based request_id propagation: every log record emitted within
  a request's async context automatically includes the request ID.
- Console + rotating file handlers.
- PII policy: callers must NEVER pass raw transcript, conversation, or
  extraction JSON to any logger call.
"""
from __future__ import annotations

import logging
import sys
from contextvars import ContextVar
from pathlib import Path

# ---------------------------------------------------------------------------
# Request ID context variable
# Middleware sets this at the start of each request so all downstream
# log records include the same correlation ID.
# ---------------------------------------------------------------------------
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")


class _RequestIDFilter(logging.Filter):
    """Inject the current request_id into every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get()  # type: ignore[attr-defined]
        return True


# ---------------------------------------------------------------------------
# Directory for persistent log files
# ---------------------------------------------------------------------------
_LOG_DIR = Path(__file__).resolve().parent.parent.parent / "experiments" / "logs"
_LOG_DIR.mkdir(parents=True, exist_ok=True)

_FORMAT = "%(asctime)s | %(levelname)s | [%(request_id)s] | %(name)s | %(message)s"
_DATE_FMT = "%Y-%m-%d %H:%M:%S"


def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    Return a configured logger with:
    - Console handler (stdout)
    - File handler (experiments/logs/app.log)
    - RequestID filter attached to both handlers

    Safe to call multiple times — returns the same instance if already configured.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    fmt = logging.Formatter(_FORMAT, datefmt=_DATE_FMT)
    rid_filter = _RequestIDFilter()

    # Console
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    console.addFilter(rid_filter)
    logger.addHandler(console)

    # File (best-effort — silently skip if directory is not writable)
    try:
        fh = logging.FileHandler(_LOG_DIR / "app.log", encoding="utf-8")
        fh.setFormatter(fmt)
        fh.addFilter(rid_filter)
        logger.addHandler(fh)
    except OSError:
        pass

    return logger


# Module-level convenience instance
app_logger = get_logger("medical_project")
