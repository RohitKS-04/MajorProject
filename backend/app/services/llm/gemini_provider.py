from __future__ import annotations

import json
import requests
from pydantic import ValidationError

from app.services.llm.base import BaseLLMProvider
from app.schemas.extraction import ExtractionResult, EXTRACTION_SCHEMA
from app.prompts.extraction import build_extraction_prompt
from app.core.config import LLM_TIMEOUT
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Gemini config via environment variables
import os

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
)


class GeminiLLMProvider(BaseLLMProvider):
    def extract(self, conversation: str) -> dict:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY not configured")

        prompt = build_extraction_prompt(conversation, EXTRACTION_SCHEMA)

        body = {
            "contents": [
                {
                    "parts": [
                        {"text": "You respond ONLY with valid JSON. No markdown."},
                        {"text": prompt},
                    ]
                }
            ]
        }

        try:
            resp = requests.post(GEMINI_URL, json=body, timeout=LLM_TIMEOUT)
            resp.raise_for_status()
        except requests.exceptions.Timeout:
            raise RuntimeError("Gemini request timeout")
        except requests.exceptions.RequestException:
            raise RuntimeError("Gemini request failed")

        data = resp.json()

        try:
            raw = data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError):
            raise ValueError("Unexpected Gemini response structure")

        raw = raw.strip()

        if raw.startswith("```"):
            raw = raw.split("```")[1].strip()

        try:
            parsed = json.loads(raw)
            result = ExtractionResult(**parsed)
        except (json.JSONDecodeError, ValidationError) as e:
            raise ValueError("Gemini returned invalid JSON") from e

        return result.to_labelled_dict()