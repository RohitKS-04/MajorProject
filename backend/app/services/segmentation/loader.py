"""
LSTM model loader — load and cache LSTM, tokenizer, label encoder.
Separated from service.py to avoid circular imports.
"""
from __future__ import annotations

import pickle

from app.core.config import MODEL_PATH, TOKENIZER_PATH, LABEL_ENCODER_PATH
from app.utils.logger import get_logger

logger = get_logger(__name__)

_lstm_model = None
_tokenizer = None
_label_encoder = None


def get_lstm_model():
    global _lstm_model
    if _lstm_model is not None:
        return _lstm_model
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"LSTM model not found: {MODEL_PATH}")
    import tensorflow as tf
    _lstm_model = tf.keras.models.load_model(str(MODEL_PATH))
    logger.info("Loaded LSTM model from %s", MODEL_PATH.name)
    return _lstm_model


def get_tokenizer():
    global _tokenizer
    if _tokenizer is not None:
        return _tokenizer
    if not TOKENIZER_PATH.exists():
        raise FileNotFoundError(f"Tokenizer not found: {TOKENIZER_PATH}")
    from tensorflow.keras.preprocessing.text import tokenizer_from_json
    _tokenizer = tokenizer_from_json(TOKENIZER_PATH.read_text(encoding="utf-8"))
    logger.info("Loaded tokenizer from %s", TOKENIZER_PATH.name)
    return _tokenizer


def get_label_encoder():
    global _label_encoder
    if _label_encoder is not None:
        return _label_encoder
    if not LABEL_ENCODER_PATH.exists():
        raise FileNotFoundError(f"Label encoder not found: {LABEL_ENCODER_PATH}")
    with open(LABEL_ENCODER_PATH, "rb") as f:
        _label_encoder = pickle.load(f)
    logger.info("Loaded label encoder from %s", LABEL_ENCODER_PATH.name)
    return _label_encoder


def is_loaded() -> bool:
    return _lstm_model is not None and _tokenizer is not None and _label_encoder is not None


def load_all() -> None:
    """Preload all LSTM components. Call at startup."""
    get_lstm_model()
    get_tokenizer()
    get_label_encoder()
