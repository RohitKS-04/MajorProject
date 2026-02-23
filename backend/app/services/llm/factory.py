"""
LLM provider factory.
All callers import only `get_llm_provider()` — they never touch a concrete class.

Supported LLM_PROVIDER values
------------------------------
  "local"  — LocalLLMProvider  (OpenAI-compatible self-hosted endpoint)
  "modal"  — ModalLLMProvider  (cloud GPU via Modal — backend stays in Docker)
  "gemini" — GeminiLLMProvider (Google Gemini REST API)
"""
from __future__ import annotations

from functools import lru_cache

from app.core.config import LLM_PROVIDER
from app.services.llm.base import BaseLLMProvider
from app.utils.logger import get_logger

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def get_llm_provider() -> BaseLLMProvider:
    """
    Return the singleton LLM provider selected by the LLM_PROVIDER env var.

    The provider is instantiated once per process lifetime (lru_cache).
    """

    if LLM_PROVIDER == "local":
        from app.services.llm.local_provider import LocalLLMProvider
        from app.core.config import LOCAL_MODEL_ID, LOCAL_ADAPTER_PATH
        logger.info(
            "LLM provider: local (in-process) | model=%s | adapter=%s",
            LOCAL_MODEL_ID, LOCAL_ADAPTER_PATH,
        )
        return LocalLLMProvider()

    if LLM_PROVIDER == "modal":
        from app.services.llm.modal_provider import ModalLLMProvider
        logger.info("LLM provider: modal (cloud GPU via Modal SDK)")
        return ModalLLMProvider()

    if LLM_PROVIDER == "gemini":
        from app.services.llm.gemini_provider import GeminiLLMProvider
        logger.info("LLM provider: gemini")
        return GeminiLLMProvider()

    raise RuntimeError(
        f"Unknown LLM_PROVIDER: '{LLM_PROVIDER}'. "
        "Valid values: 'local', 'modal', 'gemini'."
    )