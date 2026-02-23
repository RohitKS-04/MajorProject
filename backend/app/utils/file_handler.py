"""
File handling utilities — save uploads (with format conversion), transcripts,
and extraction outputs. All directory paths come from core/config.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.core.config import INPUTS_DIR, TRANSCRIPTS_DIR, OUTPUTS_DIR
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Extensions that require conversion to WAV before Whisper can process them
_CONVERT_EXTS: frozenset[str] = frozenset(
    {".mp4", ".mpeg", ".mp3", ".m4a", ".ogg", ".webm", ".flac"}
)


def _to_wav(src: Path) -> Path:
    """
    Convert any supported audio/video container to 16 kHz mono WAV via pydub/ffmpeg.
    The original file is deleted after successful conversion.
    """
    import shutil
    import pydub.utils as _pdu
    from pydub import AudioSegment

    # Point pydub at the system ffmpeg binary (important inside conda envs)
    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin:
        _pdu.get_prober_name()           # warm up pydub internals
        AudioSegment.converter = ffmpeg_bin
        AudioSegment.ffmpeg = ffmpeg_bin

    # Do NOT pass format= — let ffmpeg auto-detect the container.
    # Passing format="mpeg" causes ffmpeg to fail ("mpegvideo" is the correct name).
    audio = AudioSegment.from_file(str(src))
    audio = audio.set_frame_rate(16000).set_channels(1)

    wav_path = src.with_suffix(".wav")
    audio.export(str(wav_path), format="wav")
    logger.info("Converted %s → %s", src.name, wav_path.name)

    src.unlink(missing_ok=True)
    return wav_path


def save_upload(file_content: bytes, filename: str) -> Path:
    """
    Persist the uploaded audio to data/inputs/.
    Non-WAV files are automatically converted to 16 kHz mono WAV.

    Returns
    -------
    Path
        Path to the (possibly converted) audio file.
    """
    INPUTS_DIR.mkdir(parents=True, exist_ok=True)
    stem = Path(filename).stem
    ext = Path(filename).suffix or ".wav"
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = INPUTS_DIR / f"{stem}_{ts}{ext}"
    path.write_bytes(file_content)
    logger.info("Saved upload: %s", path.name)

    if ext.lower() in _CONVERT_EXTS:
        path = _to_wav(path)

    return path


def save_transcript(text: str, source_stem: str) -> Path:
    """Save raw Whisper transcript to data/transcripts/."""
    TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = TRANSCRIPTS_DIR / f"{source_stem}_{ts}.txt"
    path.write_text(text, encoding="utf-8")
    logger.info("Saved transcript: %s", path.name)
    return path


def save_extraction(data: dict, source_stem: str = "") -> Path:
    """Save validated extraction JSON to data/outputs/."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"extraction_{source_stem}_{ts}.json" if source_stem else f"extraction_{ts}.json"
    path = OUTPUTS_DIR / name
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info("Saved extraction: %s", path.name)
    return path
