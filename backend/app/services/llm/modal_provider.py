"""
Modal LLM provider — calls MedicalLLM.extract deployed in modal_llm_service.py.

The backend runs in Docker. This provider makes a remote call to the Modal
GPU microservice via the Modal SDK. The backend is never deployed to Modal.

MODAL FUNCTION PATH
-------------------
Resolved entirely from environment variables:

    MODAL_APP_NAME       App name  (must match modal.App name in modal_llm_service.py)
    MODAL_CLASS_NAME     Class name (must match @app.cls class in modal_llm_service.py)
    MODAL_METHOD_NAME    Method name (must match @modal.method in modal_llm_service.py)

PII POLICY: Never log conversation text or extraction JSON.
Log only metadata and structured error types.
"""
from __future__ import annotations

import json
import os

from pydantic import ValidationError

from app.prompts.extraction import build_extraction_prompt
from app.schemas.extraction import ExtractionResult, EXTRACTION_SCHEMA
from app.services.llm.base import BaseLLMProvider
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Modal function coordinates — fully env-driven, zero hardcoded names
# ---------------------------------------------------------------------------
_MODAL_APP_NAME    = os.getenv("MODAL_APP_NAME",    "medical-llm-service")
_MODAL_CLASS_NAME  = os.getenv("MODAL_CLASS_NAME",  "MedicalLLM")
_MODAL_METHOD_NAME = os.getenv("MODAL_METHOD_NAME", "extract")


class ModalLLMProvider(BaseLLMProvider):
    """
    Calls MedicalLLM.extract deployed via modal_llm_service.py.

    The Modal Cls is looked up lazily on first construction via
    `modal.Cls.lookup(app_name, class_name)` which resolves to the
    deployed GPU class on the Modal platform.

    The backend (Docker/FastAPI) is NEVER deployed to Modal.
    """

    def __init__(self) -> None:
        try:
            from modal import Cls
            # Cls.lookup resolves the @app.cls class on the Modal platform
            _cls = Cls.lookup(_MODAL_APP_NAME, _MODAL_CLASS_NAME)
            # Instantiate and bind the method handle
            self._fn = getattr(_cls(), _MODAL_METHOD_NAME)
        except Exception as exc:
            logger.error(
                "Failed to lookup Modal function | app=%s | class=%s | method=%s | error_type=%s",
                _MODAL_APP_NAME, _MODAL_CLASS_NAME, _MODAL_METHOD_NAME,
                type(exc).__name__,
            )
            raise RuntimeError(
                f"Modal function lookup failed: "
                f"{_MODAL_APP_NAME}.{_MODAL_CLASS_NAME}.{_MODAL_METHOD_NAME}"
            ) from exc

    def extract(self, conversation: str) -> dict:
        logger.info(
            "Starting Modal LLM extraction | conversation_chars=%d | app=%s",
            len(conversation), _MODAL_APP_NAME,
        )

        prompt = build_extraction_prompt(conversation, EXTRACTION_SCHEMA)

        try:
            raw: str = self._fn.remote(prompt)
        except Exception as exc:
            logger.error(
                "Modal LLM invocation failed | error_type=%s", type(exc).__name__
            )
            raise RuntimeError("Modal LLM invocation failed") from exc

        return self._parse_and_validate(raw)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _parse_and_validate(self, raw: str) -> dict:
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            logger.error("Modal LLM returned invalid JSON | error=%s", str(exc))
            raise ValueError("Invalid JSON from Modal LLM") from exc

        try:
            result = ExtractionResult(**parsed)
        except ValidationError as exc:
            logger.error(
                "Schema validation failed | fields=%d", len(exc.errors())
            )
            raise ValueError("Modal LLM output failed schema validation") from exc

        logger.info(
            "Modal LLM extraction validated | fields_populated=%d",
            sum(1 for v in result.model_dump().values() if v not in ("", [])),
        )

        return result.to_labelled_dict()