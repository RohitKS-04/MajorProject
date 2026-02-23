"""
LSTM-based speaker segmentation service.
Classifies each sentence as DOCTOR or PATIENT in a single batch call.
Saves segmented output to data/segmented/.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
from tensorflow.keras.preprocessing.sequence import pad_sequences

from app.services.segmentation.loader import get_lstm_model, get_tokenizer, get_label_encoder
from app.core.config import SEGMENTED_DIR, MAX_SEQUENCE_LEN
from app.utils.logger import get_logger

logger = get_logger(__name__)

_SENTENCE_SPLIT_RE = r"(?<=[\.?!])\s+|\n+"


def _split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(_SENTENCE_SPLIT_RE, text) if s.strip()]


def segment_conversation(full_text: str, file_stem: str | None = None) -> str:
    """
    Segment transcript into doctor/patient-tagged conversation.

    Parameters
    ----------
    full_text : str
        Raw Whisper transcript.
    file_stem : str | None
        If provided, the segmented text is saved to data/segmented/<stem>_segmented.txt.

    Returns
    -------
    str
        Formatted conversation like "[DOCTOR] ... [PATIENT] ..."
    """
    sentences = _split_sentences(full_text)
    if not sentences:
        return ""

    model = get_lstm_model()
    tokenizer = get_tokenizer()
    label_encoder = get_label_encoder()

    sequences = tokenizer.texts_to_sequences(sentences)
    padded = pad_sequences(sequences, maxlen=MAX_SEQUENCE_LEN, padding="post")
    preds = model.predict(padded, verbose=0)
    labels = label_encoder.inverse_transform(np.argmax(preds, axis=1))

    parts = [
        f"{'[DOCTOR]' if lbl.lower() == 'doctor' else '[PATIENT]'} {sent}"
        for sent, lbl in zip(sentences, labels)
    ]
    result = " ".join(parts)

    logger.info("Segmented %d sentences", len(sentences))

    # Persist segmented output
    if file_stem:
        try:
            SEGMENTED_DIR.mkdir(parents=True, exist_ok=True)
            out_path = SEGMENTED_DIR / f"{file_stem}_segmented.txt"
            out_path.write_text(result, encoding="utf-8")
            logger.info("Saved segmented file: %s", out_path.name)
        except Exception as e:
            logger.warning("Could not save segmented file: %s", e)

    return result
