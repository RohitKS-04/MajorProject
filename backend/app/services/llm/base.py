"""
Abstract base class for all LLM providers.
Routes never import a concrete provider — only this interface.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class BaseLLMProvider(ABC):
    """
    All LLM provider implementations must implement `extract`.
    Input  : raw conversation text (str)
    Output : validated, alias-keyed dict matching ExtractionResult schema
    """

    @abstractmethod
    def extract(self, conversation: str) -> dict:
        """Run extraction and return a validated field dict."""
        ...
