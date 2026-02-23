"""
Central configuration — single source of truth for all settings.

All values are environment-driven with sensible defaults.
No hardcoded paths, names, or credentials.

Provider routing
----------------
  LLM_PROVIDER     local | modal | gemini   (default: local)
  WHISPER_PROVIDER local | modal            (default: local)

Backend runs ONLY inside Docker. It never runs on Modal.
GPU inference is outsourced to Modal microservices when the
corresponding provider is set to "modal".

Directory layout (inside Docker)
----------------------------------
  /app/data/        → runtime data (inputs, transcripts, etc.)
  /app/models/      → model artifacts (LSTM, LoRA adapter)

Both are Docker volume mount points — nothing is baked into the image.
"""
from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Base directory layout
# Inside Docker the WORKDIR is /app, so _BACKEND_DIR resolves to /app.
# Locally (dev without Docker) it resolves relative to this file's location.
# ---------------------------------------------------------------------------
_BACKEND_DIR: Path = Path(__file__).resolve().parent.parent.parent   # backend/ or /app/

BASE_DIR: Path = _BACKEND_DIR  # kept for backward compat

DATA_DIR:   Path = Path(os.getenv("DATA_DIR",   str(_BACKEND_DIR / "data")))
MODELS_DIR: Path = Path(os.getenv("MODELS_DIR", str(_BACKEND_DIR / "models")))

# ---------------------------------------------------------------------------
# Data sub-directories (created at startup via ensure_dirs())
# ---------------------------------------------------------------------------
INPUTS_DIR:     Path = DATA_DIR / "inputs"
TRANSCRIPTS_DIR: Path = DATA_DIR / "transcripts"
SEGMENTED_DIR:  Path = DATA_DIR / "segmented"
OUTPUTS_DIR:    Path = DATA_DIR / "outputs"

# ---------------------------------------------------------------------------
# LSTM model paths
# ---------------------------------------------------------------------------
LSTM_DIR:           Path = MODELS_DIR / "lstm"
MODEL_PATH:         Path = LSTM_DIR / "best_model.keras"
TOKENIZER_PATH:     Path = LSTM_DIR / "tokenizer.json"
LABEL_ENCODER_PATH: Path = LSTM_DIR / "label_encoder.pkl"

# Fallback to legacy filename
if not MODEL_PATH.exists() and (LSTM_DIR / "speaker_lstm.keras").exists():
    MODEL_PATH = LSTM_DIR / "speaker_lstm.keras"

# ---------------------------------------------------------------------------
# Whisper settings
# ---------------------------------------------------------------------------
WHISPER_MODEL_NAME: str       = os.getenv("WHISPER_MODEL",    "medium")
WHISPER_LANGUAGE:   str | None = os.getenv("WHISPER_LANGUAGE") or None  # None = auto

# ---------------------------------------------------------------------------
# LSTM settings
# ---------------------------------------------------------------------------
MAX_SEQUENCE_LEN: int = int(os.getenv("MAX_SEQUENCE_LEN", "120"))

# ---------------------------------------------------------------------------
# LLM provider selection
# ---------------------------------------------------------------------------
LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "local")

# ---------------------------------------------------------------------------
# Local in-process LLM settings  (LLM_PROVIDER=local)
# Model and adapter are loaded directly in-process (Llama-3-8B + QLoRA).
# ---------------------------------------------------------------------------
LOCAL_MODEL_ID:           str = os.getenv("LOCAL_MODEL_ID",           "meta-llama/Meta-Llama-3-8B-Instruct")
LOCAL_ADAPTER_PATH:       str = os.getenv("LOCAL_ADAPTER_PATH",       "/app/models/llm/lora")
LOCAL_LLM_MAX_NEW_TOKENS: int = int(os.getenv("LOCAL_LLM_MAX_NEW_TOKENS", "800"))
HF_TOKEN:                 str = os.getenv("HF_TOKEN", "")

# ---------------------------------------------------------------------------
# Gemini settings (used when LLM_PROVIDER=gemini)
# ---------------------------------------------------------------------------
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL:   str = os.getenv("GEMINI_MODEL",   "gemini-2.5-flash")

# ---------------------------------------------------------------------------
# Upload limits
# ---------------------------------------------------------------------------
MAX_UPLOAD_MB:    int = int(os.getenv("MAX_UPLOAD_MB",    "25"))
MAX_UPLOAD_BYTES: int = MAX_UPLOAD_MB * 1024 * 1024

# ---------------------------------------------------------------------------
# Rate limiting (applied to POST /extract only)
# ---------------------------------------------------------------------------
RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", "10"))
RATE_LIMIT_WINDOW:   int = int(os.getenv("RATE_LIMIT_WINDOW",   "60"))  # seconds

# ---------------------------------------------------------------------------
# CORS origins
# ---------------------------------------------------------------------------
CORS_ORIGINS: list[str] = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:80",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    # Docker frontend service
    "http://frontend:80",
    "http://frontend:5173",
]

# ---------------------------------------------------------------------------
# Modal LLM service coordinates (used by modal_provider.py)
# Must match the names in modal_llm_service.py and .env
# ---------------------------------------------------------------------------
MODAL_APP_NAME:    str = os.getenv("MODAL_APP_NAME",    "medical-llm-service")
MODAL_CLASS_NAME:  str = os.getenv("MODAL_CLASS_NAME",  "MedicalLLM")
MODAL_METHOD_NAME: str = os.getenv("MODAL_METHOD_NAME", "extract")

# Modal Whisper service coordinates (used by transcription/service.py)
MODAL_WHISPER_APP_NAME:   str = os.getenv("MODAL_WHISPER_APP_NAME",   "medical-whisper-service")
MODAL_WHISPER_CLASS_NAME: str = os.getenv("MODAL_WHISPER_CLASS_NAME", "MedicalWhisper")
MODAL_WHISPER_METHOD:     str = os.getenv("MODAL_WHISPER_METHOD",     "transcribe")


# ---------------------------------------------------------------------------
# Directory initialisation
# ---------------------------------------------------------------------------
def ensure_dirs() -> None:
    """Create all runtime data directories if they do not exist."""
    for d in (INPUTS_DIR, TRANSCRIPTS_DIR, SEGMENTED_DIR, OUTPUTS_DIR):
        d.mkdir(parents=True, exist_ok=True)
