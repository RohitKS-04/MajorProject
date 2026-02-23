#!/usr/bin/env python3
"""
bootstrap_modal.py — One-shot Modal environment setup.

Run automatically by entrypoint.sh when LLM_PROVIDER=modal OR
WHISPER_PROVIDER=modal. Safe to run multiple times (fully idempotent).

What it does
------------
1. Authenticates with Modal using MODAL_TOKEN_ID + MODAL_TOKEN_SECRET.
2. Creates the medical-models volume (LSTM artifacts) if it does not exist.
3. Creates the medical-lora-output volume (LoRA adapter) if it does not exist.
4. Uploads LSTM artifacts from /app/models/lstm → medical-models volume.
5. Uploads LoRA adapter from /app/models/llm/lora → medical-lora-output volume.
6. Creates the HuggingFace secret from HF_TOKEN if it does not exist.
7. Deploys modal_llm_service.py   (if LLM_PROVIDER=modal).
8. Deploys modal_whisper_service.py (if WHISPER_PROVIDER=modal).

Required environment variables
-------------------------------
MODAL_TOKEN_ID         Modal API token ID
MODAL_TOKEN_SECRET     Modal API token secret

Optional environment variables (all have sensible defaults)
-----------------------------------------------------------
LLM_PROVIDER               local | modal | gemini   (default: local)
WHISPER_PROVIDER           local | modal            (default: local)

MODAL_MODELS_VOLUME_NAME   Volume for LSTM artifacts (default: medical-models)
MODAL_LORA_VOLUME_NAME     Volume for LoRA adapter   (default: medical-lora-output)
MODAL_LLM_SECRET_NAME      HF secret name            (default: huggingface)
HF_TOKEN                   HuggingFace token (required when LLM_PROVIDER=modal)

LSTM_LOCAL_DIR             Host path to LSTM artifacts (default: /app/models/lstm)
LORA_LOCAL_DIR             Host path to LoRA adapter   (default: /app/models/llm/lora)
LSTM_VOLUME_SUBPATH        Sub-path inside volume      (default: lstm)
LORA_VOLUME_SUBPATH        Sub-path inside volume      (default: medical-lora)

MODAL_APP_NAME             LLM service app name        (default: medical-llm-service)
MODAL_WHISPER_APP_NAME     Whisper service app name    (default: medical-whisper-service)
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _env(key: str, default: str = "") -> str:
    return os.getenv(key, default)


def _require_env(key: str) -> str:
    val = os.getenv(key)
    if not val:
        print(f"[bootstrap] ERROR: Required env var '{key}' is not set.", file=sys.stderr)
        sys.exit(1)
    return val


def _banner(msg: str) -> None:
    print(f"\n{'='*60}")
    print(f"  {msg}")
    print(f"{'='*60}")


# ---------------------------------------------------------------------------
# Step 1 — Authenticate with Modal
# ---------------------------------------------------------------------------

def authenticate() -> None:
    _banner("Authenticating with Modal")
    token_id     = _require_env("MODAL_TOKEN_ID")
    token_secret = _require_env("MODAL_TOKEN_SECRET")

    # modal.config programmatic auth (no CLI interaction needed)
    import modal.config as _mc
    _mc.config["token_id"]     = token_id
    _mc.config["token_secret"] = token_secret
    print("[bootstrap] Modal credentials configured.")


# ---------------------------------------------------------------------------
# Step 2 — Volume helpers
# ---------------------------------------------------------------------------

def _ensure_volume(volume_name: str) -> "modal.Volume":
    import modal
    print(f"[bootstrap] Ensuring volume exists: {volume_name}")
    vol = modal.Volume.from_name(volume_name, create_if_missing=True)
    print(f"[bootstrap] Volume ready: {volume_name}")
    return vol


def _upload_directory(volume_name: str, local_dir: Path, remote_subpath: str) -> None:
    """
    Upload all files from *local_dir* into *volume_name* under *remote_subpath*.
    Idempotent: files already present on the volume are overwritten.
    """
    import modal

    if not local_dir.exists():
        print(f"[bootstrap] WARN: local dir does not exist, skipping upload: {local_dir}")
        return

    files = list(local_dir.rglob("*"))
    if not files:
        print(f"[bootstrap] WARN: no files found in {local_dir}, skipping upload.")
        return

    print(f"[bootstrap] Uploading {len(list(local_dir.rglob('*f')))} files from {local_dir} → /{remote_subpath}")

    vol = modal.Volume.from_name(volume_name, create_if_missing=False)

    with vol.batch_upload(force=True) as batch:
        for item in local_dir.rglob("*"):
            if item.is_file():
                relative = item.relative_to(local_dir)
                remote_path = f"{remote_subpath}/{relative.as_posix()}"
                batch.put_file(str(item), remote_path)
                print(f"[bootstrap]   {item.name} → /{remote_path}")

    print(f"[bootstrap] Upload complete for volume: {volume_name}")


# ---------------------------------------------------------------------------
# Step 3 — HuggingFace secret
# ---------------------------------------------------------------------------

def _ensure_hf_secret(secret_name: str, hf_token: str) -> None:
    import modal
    print(f"[bootstrap] Ensuring HuggingFace secret: {secret_name}")
    try:
        # Try to look up; if it exists we leave it as-is (idempotent)
        modal.Secret.from_name(secret_name)
        print(f"[bootstrap] Secret already exists: {secret_name} (not overwriting)")
    except Exception:
        # Secret does not exist — create it via CLI subprocess
        # (modal.Secret.create is not yet part of the public Python API)
        result = subprocess.run(
            [
                sys.executable, "-m", "modal", "secret", "create",
                secret_name,
                f"HF_TOKEN={hf_token}",
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            print(f"[bootstrap] Secret created: {secret_name}")
        else:
            # May fail if secret already exists with different name — not fatal
            print(f"[bootstrap] WARN: secret create returned non-zero: {result.stderr.strip()}")


# ---------------------------------------------------------------------------
# Step 4 — Deploy Modal services
# ---------------------------------------------------------------------------

def _deploy_service(service_file: str, app_name: str) -> None:
    """Deploy a Modal service file using the modal CLI."""
    service_path = Path("/app") / service_file
    if not service_path.exists():
        print(f"[bootstrap] ERROR: service file not found: {service_path}", file=sys.stderr)
        sys.exit(1)

    print(f"[bootstrap] Deploying {service_file} as app '{app_name}' ...")
    result = subprocess.run(
        [sys.executable, "-m", "modal", "deploy", str(service_path)],
        capture_output=False,   # let output stream to stdout/stderr
    )
    if result.returncode != 0:
        print(f"[bootstrap] ERROR: deployment failed for {service_file}", file=sys.stderr)
        sys.exit(result.returncode)
    print(f"[bootstrap] Deployment complete: {app_name}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    llm_provider     = _env("LLM_PROVIDER",     "local")
    whisper_provider = _env("WHISPER_PROVIDER",  "local")

    need_modal = (llm_provider == "modal") or (whisper_provider == "modal")
    if not need_modal:
        print("[bootstrap] Neither LLM_PROVIDER nor WHISPER_PROVIDER is 'modal'. Skipping bootstrap.")
        return

    # ── Auth ──────────────────────────────────────────────────────────────────
    authenticate()

    # ── Volumes ───────────────────────────────────────────────────────────────
    models_volume_name = _env("MODAL_MODELS_VOLUME_NAME", "medical-models")
    lora_volume_name   = _env("MODAL_LORA_VOLUME_NAME",   "medical-lora-output")

    _ensure_volume(models_volume_name)
    _ensure_volume(lora_volume_name)

    # ── Upload LSTM artifacts ─────────────────────────────────────────────────
    lstm_local  = Path(_env("LSTM_LOCAL_DIR",      "/app/models/lstm"))
    lstm_subpath = _env("LSTM_VOLUME_SUBPATH",     "lstm")
    _upload_directory(models_volume_name, lstm_local, lstm_subpath)

    # ── Upload LoRA adapter (only needed if LLM_PROVIDER=modal) ───────────────
    if llm_provider == "modal":
        lora_local   = Path(_env("LORA_LOCAL_DIR",     "/app/models/llm/lora"))
        lora_subpath  = _env("LORA_VOLUME_SUBPATH",    "medical-lora")
        _upload_directory(lora_volume_name, lora_local, lora_subpath)

        # ── HuggingFace secret ────────────────────────────────────────────────
        hf_token     = _require_env("HF_TOKEN")
        secret_name  = _env("MODAL_LLM_SECRET_NAME", "huggingface")
        _ensure_hf_secret(secret_name, hf_token)

        # ── Deploy LLM service ────────────────────────────────────────────────
        llm_app_name = _env("MODAL_APP_NAME", "medical-llm-service")
        _deploy_service("modal_llm_service.py", llm_app_name)

    # ── Deploy Whisper service (optional) ─────────────────────────────────────
    if whisper_provider == "modal":
        whisper_app_name = _env("MODAL_WHISPER_APP_NAME", "medical-whisper-service")
        _deploy_service("modal_whisper_service.py", whisper_app_name)

    _banner("Bootstrap complete!")
    print("[bootstrap] All Modal resources are ready.")


if __name__ == "__main__":
    main()
