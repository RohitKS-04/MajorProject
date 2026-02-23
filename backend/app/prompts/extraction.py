"""
Prompt builder for clinical extraction.
Completely decoupled from the LLM provider — takes conversation text
and the schema dict, returns a ready-to-send prompt string.
"""
from __future__ import annotations

import json


def build_extraction_prompt(conversation: str, schema: dict) -> str:
    """
    Build the full extraction prompt.

    Parameters
    ----------
    conversation : str
        The segmented doctor–patient conversation text.
    schema : dict
        The canonical field schema with default values, used as the JSON template.

    Returns
    -------
    str
        A self-contained prompt ready to be sent to any LLM.
    """
    schema_str = json.dumps(schema, indent=2)

    return f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
You are a clinical information extraction assistant.
Return ONLY valid JSON.
Missing string fields must be "".
Missing list fields must be [].
<|eot_id|>
<|start_header_id|>user<|end_header_id|>
Extract structured dental and medical information.

STRICT JSON SCHEMA:
{schema_str}

Conversation:
{conversation}
<|eot_id|>
<|start_header_id|>assistant<|end_header_id|>
"""
