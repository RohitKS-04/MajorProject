"""
modal_llm_service.py — Standalone Modal GPU microservice for LLM inference.

This file defines ONLY the GPU inference service. The FastAPI backend
NEVER runs on Modal. The backend calls this service via Modal SDK
(Function.lookup / Cls.lookup) from inside Docker.

Deployment (automated by bootstrap_modal.py):
    modal deploy backend/modal_llm_service.py

Invocation (from app/services/llm/modal_provider.py):
    from modal import Cls
    cls = Cls.lookup(MODAL_APP_NAME, MODAL_CLASS_NAME)
    result = cls().extract.remote(prompt)

All configuration is environment-variable driven — nothing is hardcoded.

Required env vars (set in .env, passed to bootstrap script):
    MODAL_APP_NAME          Name of the Modal app (default: medical-llm-service)
    MODAL_CLASS_NAME        Name of the @app.cls class (default: MedicalLLM)
    MODAL_LLM_SECRET_NAME   Name of the Modal HF secret (default: huggingface)
    MODAL_LORA_VOLUME_NAME  Volume holding the LoRA adapter (default: medical-lora-output)
    MODAL_ADAPTER_SUBPATH   Subpath inside the volume    (default: medical-lora)
    MODAL_MODEL_ID          Base HF model ID             (default: meta-llama/Meta-Llama-3-8B-Instruct)
    MODAL_GPU               GPU type                     (default: A10G)
"""
from __future__ import annotations

import os

import modal

# ---------------------------------------------------------------------------
# App — name is the lookup key used by modal_provider.py
# ---------------------------------------------------------------------------
_APP_NAME = os.getenv("MODAL_APP_NAME", "medical-llm-service")
app = modal.App(_APP_NAME)

# ---------------------------------------------------------------------------
# Container image — only inference dependencies; no FastAPI / uvicorn
# ---------------------------------------------------------------------------
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "torch==2.2.1",
        "transformers>=4.40.0",
        "peft>=0.10.0",
        "bitsandbytes>=0.43.0",
        "accelerate>=0.29.0",
        "scipy",
    )
)

# ---------------------------------------------------------------------------
# Volume — mounts the LoRA adapter uploaded by bootstrap_modal.py
# ---------------------------------------------------------------------------
_LORA_VOLUME_NAME = os.getenv("MODAL_LORA_VOLUME_NAME", "medical-lora-output")
_ADAPTER_MOUNT    = "/output"
_ADAPTER_SUBPATH  = os.getenv("MODAL_ADAPTER_SUBPATH", "medical-lora")
_ADAPTER_PATH     = f"{_ADAPTER_MOUNT}/{_ADAPTER_SUBPATH}"

_MODEL_ID = os.getenv("MODAL_MODEL_ID", "meta-llama/Meta-Llama-3-8B-Instruct")
_GPU_TYPE = os.getenv("MODAL_GPU", "A10G")

_HF_SECRET_NAME = os.getenv("MODAL_LLM_SECRET_NAME", "huggingface")

lora_volume = modal.Volume.from_name(_LORA_VOLUME_NAME, create_if_missing=False)


# ---------------------------------------------------------------------------
# GPU class — model loaded ONCE per container (not per request)
# ---------------------------------------------------------------------------
@app.cls(
    gpu=_GPU_TYPE,
    image=image,
    volumes={_ADAPTER_MOUNT: lora_volume},
    secrets=[modal.Secret.from_name(_HF_SECRET_NAME)],
    timeout=600,           # 10 min for cold-start model load
    scaledown_window=300,  # keep warm 5 min after last request
)
class MedicalLLM:
    """
    Container-lifetime LLM class.

    @modal.enter runs ONCE when the container boots — the base model and
    LoRA adapter are loaded into GPU memory and held for the lifetime of
    the container. All subsequent calls to `extract` reuse the cached model.
    """

    @modal.enter()
    def load_model(self) -> None:
        """Load tokeniser and 4-bit quantised Llama-3 + LoRA adapter."""
        import torch
        from transformers import (
            AutoTokenizer,
            AutoModelForCausalLM,
            BitsAndBytesConfig,
        )
        from peft import PeftModel

        print(f"[MedicalLLM] Loading base model: {_MODEL_ID}")
        self.tokenizer = AutoTokenizer.from_pretrained(_MODEL_ID)
        self.tokenizer.pad_token = self.tokenizer.eos_token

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
        )

        print(f"[MedicalLLM] Loading LoRA adapter from: {_ADAPTER_PATH}")
        self.model = PeftModel.from_pretrained(base_model, _ADAPTER_PATH)
        self.model.eval()
        print("[MedicalLLM] Model ready.")

    @modal.method()
    def extract(self, prompt: str) -> str:
        """
        Run inference on *prompt* and return a validated JSON string.

        Parameters
        ----------
        prompt : str
            Full extraction prompt built by app/prompts/extraction.py.

        Returns
        -------
        str
            A JSON string containing the structured clinical fields.

        Raises
        ------
        RuntimeError
            If the model produces no JSON object or produces invalid JSON.
        """
        import json
        import re
        import torch

        inputs = self.tokenizer(prompt, return_tensors="pt").to("cuda")

        with torch.no_grad():
            output = self.model.generate(
                **inputs,
                max_new_tokens=800,
                temperature=0.0,
                do_sample=False,
            )

        decoded = self.tokenizer.decode(output[0], skip_special_tokens=True)

        # Extract the LAST outermost JSON object in the output
        # (the model may echo part of the prompt before the JSON)
        match = re.search(r"\{.*\}", decoded, re.DOTALL)
        if not match:
            raise RuntimeError("No JSON object found in model output")

        json_str = match.group(0).strip()

        try:
            parsed = json.loads(json_str)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Generated JSON is invalid: {exc}") from exc

        return json.dumps(parsed)
