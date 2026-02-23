# ============================================================
# Medical Project Backend — Docker image
#
# The backend ALWAYS runs inside Docker.
# It NEVER runs on Modal.
# GPU inference is outsourced to Modal microservices.
# ============================================================

FROM python:3.11-slim

# ── System dependencies ──────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg \
        libsndfile1 \
        git \
        curl \
    && rm -rf /var/lib/apt/lists/*

# ── Working directory ────────────────────────────────────────
WORKDIR /app

# ── Python dependencies ──────────────────────────────────────
# Copy requirements first for Docker layer cache efficiency
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt

# ── Application source ───────────────────────────────────────
COPY app/                   ./app/
COPY scripts/               ./scripts/
COPY modal_llm_service.py   ./modal_llm_service.py
COPY modal_whisper_service.py ./modal_whisper_service.py
COPY entrypoint.sh          ./entrypoint.sh

# ── Entrypoint must be executable ───────────────────────────
RUN chmod +x /app/entrypoint.sh

# ── Runtime directory stubs (volumes will be mounted here) ───
RUN mkdir -p \
        /app/data/inputs \
        /app/data/transcripts \
        /app/data/segmented \
        /app/data/outputs \
        /app/models/lstm \
        /app/models/llm/lora

# ── Unprivileged user ────────────────────────────────────────
RUN useradd --create-home --shell /bin/bash appuser \
 && chown -R appuser:appuser /app
USER appuser

# ── Runtime environment defaults ────────────────────────────
# Override all of these via docker-compose.yml / .env
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    WHISPER_MODEL=medium \
    WHISPER_PROVIDER=local \
    LLM_PROVIDER=local \
    LLM_URL=http://host.docker.internal:8001/v1/chat/completions \
    LLM_TIMEOUT=60 \
    LLM_TEMPERATURE=0.1 \
    LLM_MAX_TOKENS=1500 \
    MAX_UPLOAD_MB=25 \
    RATE_LIMIT_REQUESTS=10 \
    RATE_LIMIT_WINDOW=60 \
    MAX_SEQUENCE_LEN=120 \
    UVICORN_WORKERS=1 \
    LOG_LEVEL=info

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
