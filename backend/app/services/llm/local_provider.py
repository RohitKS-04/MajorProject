"""
Local LLM provider — loads Meta Llama 3 8B + QLoRA adapter in-process.

This provider uses the same model stack as the Modal GPU microservice
(modal_llm_service.py), but runs entirely inside the Docker backend
container on whatever hardware is available locally (CPU or GPU).

The model is loaded ONCE at construction time and held in memory for
the lifetime of the process — subsequent calls to `extract` reuse the
already-loaded model, so there is no per-request cold start.

Configuration (all from environment variables)
----------------------------------------------
  LOCAL_MODEL_ID          Base HF model ID
                          (default: meta-llama/Meta-Llama-3-8B-Instruct)
  LOCAL_ADAPTER_PATH      Absolute path to the QLoRA adapter directory
                          (default: /app/models/llm/lora)
  LOCAL_LLM_MAX_NEW_TOKENS  Max tokens to generate (default: 800)
  HF_TOKEN                HuggingFace token for gated model download (optional)

Hardware notes
--------------
  • On a host with a CUDA GPU, bitsandbytes 4-bit quantisation is used
    automatically (same NF4 config as the Modal service).
  • On CPU-only hosts, 4-bit quantisation is disabled and the model runs
    in fp32 / bf16 — much slower but fully functional for testing.

PII POLICY: Never log conversation text, transcript, or extraction JSON.
Log only provider metadata and structured error types.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from pydantic import ValidationError

from app.prompts.extraction import build_extraction_prompt
from app.schemas.extraction import ExtractionResult, EXTRACTION_SCHEMA
from app.services.llm.base import BaseLLMProvider
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Configuration — all from env, no hardcoded values
# ---------------------------------------------------------------------------
_MODEL_ID       = os.getenv("LOCAL_MODEL_ID",       "meta-llama/Meta-Llama-3-8B-Instruct")
_ADAPTER_PATH   = os.getenv("LOCAL_ADAPTER_PATH",   "/app/models/llm/lora")
_MAX_NEW_TOKENS = int(os.getenv("LOCAL_LLM_MAX_NEW_TOKENS", "800"))
_HF_TOKEN       = os.getenv("HF_TOKEN", "") or None  # None = no auth


class LocalLLMProvider(BaseLLMProvider):
    """
    In-process Llama-3-8B + QLoRA provider.

    Mirrors the Modal GPU microservice (MedicalLLM class) but runs locally
    inside Docker. The model is quantised to 4-bit NF4 on CUDA hosts;
    on CPU-only hosts it falls back to full-precision loading.
    """

    def __init__(self) -> None:
        logger.info(
            "LocalLLMProvider init | model=%s | adapter=%s",
            _MODEL_ID, _ADAPTER_PATH,
        )
        self._load_model()

    # ------------------------------------------------------------------
    # Model loading (once per process)
    # ------------------------------------------------------------------

    def _load_model(self) -> None:
        """Load tokeniser, base model (4-bit if CUDA available), and LoRA adapter."""
        import torch
        from transformers import (
            AutoTokenizer,
            AutoModelForCausalLM,
            BitsAndBytesConfig,
        )
        from peft import PeftModel

        use_cuda = torch.cuda.is_available()
        logger.info(
            "Loading base model | model_id=%s | cuda=%s",
            _MODEL_ID, use_cuda,
        )

        self.tokenizer = AutoTokenizer.from_pretrained(
            _MODEL_ID,
            token=_HF_TOKEN,
        )
        self.tokenizer.pad_token = self.tokenizer.eos_token

        if use_cuda:
            # 4-bit NF4 quantisation — same config as modal_llm_service.py
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
            )
            base_model = AutoModelForCausalLM.from_pretrained(
                _MODEL_ID,
                quantization_config=bnb_config,
                device_map="auto",
                token=_HF_TOKEN,
            )
        else:
            # CPU fallback — no bitsandbytes quantisation
            logger.warning(
                "CUDA not available — loading model in full precision on CPU. "
                "Inference will be slow. Consider setting LLM_PROVIDER=gemini for CPU hosts."
            )
            base_model = AutoModelForCausalLM.from_pretrained(
                _MODEL_ID,
                device_map="cpu",
                torch_dtype="auto",
                token=_HF_TOKEN,
            )

        adapter_dir = Path(_ADAPTER_PATH)
        if adapter_dir.exists():
            logger.info("Loading QLoRA adapter from: %s", adapter_dir)
            self.model = PeftModel.from_pretrained(base_model, str(adapter_dir))
        else:
            logger.warning(
                "QLoRA adapter not found at '%s' — running base model only. "
                "Mount your adapter at LOCAL_ADAPTER_PATH or set "
                "LLM_PROVIDER=gemini / LLM_PROVIDER=modal.",
                adapter_dir,
            )
            self.model = base_model

        self.model.eval()
        self._device = "cuda" if use_cuda else "cpu"
        logger.info("LocalLLMProvider model ready | device=%s", self._device)

    # ------------------------------------------------------------------
    # BaseLLMProvider implementation
    # ------------------------------------------------------------------

    def extract(self, conversation: str) -> dict:
        """Run extraction and return a validated field dict."""
        logger.info(
            "Starting local LLM extraction | conversation_chars=%d | model=%s",
            len(conversation), _MODEL_ID,
        )
        prompt = build_extraction_prompt(conversation, EXTRACTION_SCHEMA)
        raw = self._generate(prompt)
        return self._parse_and_validate(raw)

    # ------------------------------------------------------------------
    # Inference
    # ------------------------------------------------------------------

    def _generate(self, prompt: str) -> str:
        """Tokenise *prompt*, run generation, return raw decoded output."""
        import torch

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self._device)

        with torch.no_grad():
            output = self.model.generate(
                **inputs,
                max_new_tokens=_MAX_NEW_TOKENS,
                temperature=0.0,
                do_sample=False,
            )

        decoded = self.tokenizer.decode(output[0], skip_special_tokens=True)

        # Extract the LAST outermost JSON object
        # (model may echo the prompt before generating the JSON)
        match = re.search(r"\{.*\}", decoded, re.DOTALL)
        if not match:
            raise RuntimeError("No JSON object found in local model output")

        return match.group(0).strip()

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def _parse_and_validate(self, raw: str) -> dict:
        """Parse JSON string and validate against ExtractionResult schema."""
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            logger.error("Local LLM returned invalid JSON | error=%s", str(exc))
            raise ValueError("Invalid JSON from local LLM") from exc

        try:
            result = ExtractionResult(**parsed)
        except ValidationError as exc:
            logger.error(
                "Schema validation failed | fields=%d", len(exc.errors())
            )
            raise ValueError("Local LLM output failed schema validation") from exc

        logger.info(
            "Local LLM extraction validated | fields_populated=%d",
            sum(1 for v in result.model_dump().values() if v not in ("", [])),
        )
        return result.to_labelled_dict()
