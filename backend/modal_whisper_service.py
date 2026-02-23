"""
modal_whisper_service.py — Optional standalone Modal GPU microservice for Whisper.

This file defines ONLY the Whisper transcription service. The FastAPI
backend NEVER runs on Modal. The backend calls this service via Modal SDK
from inside Docker, only when WHISPER_PROVIDER=modal.

Deployment (automated by bootstrap_modal.py when WHISPER_PROVIDER=modal):
    modal deploy backend/modal_whisper_service.py

Invocation (from app/services/transcription/service.py when provider=modal):
    from modal import Cls
    cls = Cls.lookup(MODAL_WHISPER_APP_NAME, MODAL_WHISPER_CLASS_NAME)
    transcript = cls().transcribe.remote(audio_bytes, language)

Required env vars:
    MODAL_WHISPER_APP_NAME      Modal app name (default: medical-whisper-service)
    MODAL_WHISPER_CLASS_NAME    Class name     (default: MedicalWhisper)
    MODAL_WHISPER_GPU           GPU type       (default: T4)
    WHISPER_MODEL               Model size     (default: medium)
"""
from __future__ import annotations

import os

import modal

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
_APP_NAME = os.getenv("MODAL_WHISPER_APP_NAME", "medical-whisper-service")
app = modal.App(_APP_NAME)

# ---------------------------------------------------------------------------
# Container image
# ---------------------------------------------------------------------------
_GPU_TYPE = os.getenv("MODAL_WHISPER_GPU", "T4")
_WHISPER_MODEL = os.getenv("WHISPER_MODEL", "medium")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg", "libsndfile1")
    .pip_install(
        "openai-whisper>=20231117",
        "torch>=2.0.0",
        "torchaudio>=2.0.0",
        "numpy",
        "scipy",
        "soundfile",
    )
)


# ---------------------------------------------------------------------------
# GPU class
# ---------------------------------------------------------------------------
@app.cls(
    gpu=_GPU_TYPE,
    image=image,
    timeout=300,
    scaledown_window=120,
)
class MedicalWhisper:
    """
    Container-lifetime Whisper class.

    @modal.enter loads the Whisper model ONCE per container and holds it
    in GPU memory for all subsequent transcription requests.
    """

    @modal.enter()
    def load_model(self) -> None:
        import whisper as _whisper
        print(f"[MedicalWhisper] Loading Whisper model: {_WHISPER_MODEL}")
        self.model = _whisper.load_model(_WHISPER_MODEL)
        print(f"[MedicalWhisper] Whisper ready ({_WHISPER_MODEL})")

    @modal.method()
    def transcribe(self, audio_bytes: bytes, language: str | None = None) -> str:
        """
        Transcribe raw audio bytes and return the transcript text.

        Parameters
        ----------
        audio_bytes : bytes
            Raw audio file content (WAV or any ffmpeg-supported format).
        language : str | None
            BCP-47 language code, or None for auto-detection.

        Returns
        -------
        str
            The transcript text, stripped of leading/trailing whitespace.
        """
        import io
        import tempfile
        import os
        import soundfile as sf
        import numpy as np

        # Write bytes to a temp file so Whisper can read it
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            result = self.model.transcribe(
                tmp_path,
                task="transcribe",
                language=language,
            )
            text = (result.get("text") or "").strip()
        finally:
            os.unlink(tmp_path)

        return text
