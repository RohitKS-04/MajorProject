#!/usr/bin/env bash
# =============================================================================
# entrypoint.sh — Docker backend container entry point
#
# Execution order:
#   1. Install / verify Python dependencies  (already baked into image,
#      but re-runs pip install for any volume-mounted overrides)
#   2. Run bootstrap_modal.py if LLM_PROVIDER=modal OR WHISPER_PROVIDER=modal
#   3. Start uvicorn
#
# All behaviour is driven by environment variables — no manual steps required.
# =============================================================================
set -euo pipefail

echo "[entrypoint] Backend container starting..."
echo "[entrypoint] LLM_PROVIDER=${LLM_PROVIDER:-local}"
echo "[entrypoint] WHISPER_PROVIDER=${WHISPER_PROVIDER:-local}"

# ---------------------------------------------------------------------------
# Step 1 — Ensure runtime data directories exist
# (owner is appuser; directories are created here rather than Dockerfile
#  so that bind-mounted volumes also get the sub-directories)
# ---------------------------------------------------------------------------
mkdir -p \
    /app/data/inputs \
    /app/data/transcripts \
    /app/data/segmented \
    /app/data/outputs

echo "[entrypoint] Data directories ready."

# ---------------------------------------------------------------------------
# Step 2 — Bootstrap Modal (only when provider = modal)
# ---------------------------------------------------------------------------
if [[ "${LLM_PROVIDER:-local}" == "modal" || "${WHISPER_PROVIDER:-local}" == "modal" ]]; then
    echo "[entrypoint] Modal provider detected — running bootstrap_modal.py..."
    python /app/scripts/bootstrap_modal.py
    echo "[entrypoint] Bootstrap complete."
else
    echo "[entrypoint] Local providers only — skipping Modal bootstrap."
fi

# ---------------------------------------------------------------------------
# Step 3 — Start the FastAPI server
# ---------------------------------------------------------------------------
echo "[entrypoint] Starting uvicorn on 0.0.0.0:8000..."
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers "${UVICORN_WORKERS:-1}" \
    --log-level "${LOG_LEVEL:-info}"
