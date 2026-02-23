"""
Pydantic extraction schema — single source of truth for the clinical output shape.

Fields with type `str` default to "".
Fields with type `list[str]` default to [].

The LLM is prompted to fill every key. The validator coerces / rejects bad shapes.
"""
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class ExtractionResult(BaseModel):
    """Validated, typed representation of one clinical extraction."""

    # Chief complaint & pain profile
    chief_complaint: str = Field("", alias="Chief Complaint")
    presenting_problem: str = Field("", alias="Presenting Problem")
    pain_severity: str = Field("", alias="Pain Severity")
    pain_character: str = Field("", alias="Pain Character")
    pain_triggers: str = Field("", alias="Pain Triggers")
    night_pain: str = Field("", alias="Night Pain")
    pain_duration: str = Field("", alias="Pain Duration")
    pain_radiation: str = Field("", alias="Pain Radiation")

    # Medications & medical background
    medications: list[str] = Field(default_factory=list, alias="Medications")
    medical_history: str = Field("", alias="Medical History")
    allergies: str = Field("", alias="Allergies")
    dental_history: str = Field("", alias="Dental History")

    # Family history
    family_members: list[str] = Field(default_factory=list, alias="Family Members")
    family_conditions: list[str] = Field(default_factory=list, alias="Family Conditions")
    family_condition_duration: str = Field("", alias="Family Condition Duration")

    # Personal / social history
    marital_status: str = Field("", alias="Marital Status")
    diet: str = Field("", alias="Diet")
    sleep: str = Field("", alias="Sleep")
    menstruation: str = Field("", alias="Menstruation")

    # Oral hygiene habits
    brushing_frequency: str = Field("", alias="Brushing Frequency")
    brush_type: str = Field("", alias="Brush Type")
    brushing_technique: str = Field("", alias="Brushing Technique")
    brushing_duration: str = Field("", alias="Brushing Duration")
    brush_change_frequency: str = Field("", alias="Brush Change Frequency")

    # Social habits
    smoking: str = Field("", alias="Smoking")
    alcohol: str = Field("", alias="Alcohol")
    nail_biting: str = Field("", alias="Nail Biting")

    model_config = {"populate_by_name": True}

    # ------------------------------------------------------------------
    # Coerce unexpected types gracefully rather than hard-failing
    # ------------------------------------------------------------------
    @field_validator(
        "chief_complaint", "presenting_problem", "pain_severity", "pain_character",
        "pain_triggers", "night_pain", "pain_duration", "pain_radiation",
        "medical_history", "allergies", "dental_history", "family_condition_duration",
        "marital_status", "diet", "sleep", "menstruation", "brushing_frequency",
        "brush_type", "brushing_technique", "brushing_duration",
        "brush_change_frequency", "smoking", "alcohol", "nail_biting",
        mode="before",
    )
    @classmethod
    def coerce_str(cls, v: object) -> str:
        """Coerce non-string to empty string so the model never errors on bad LLM output."""
        if isinstance(v, str):
            return v.strip()
        return ""

    @field_validator("medications", "family_members", "family_conditions", mode="before")
    @classmethod
    def coerce_list(cls, v: object) -> list[str]:
        """Coerce non-list to empty list; ensure every element is a string."""
        if isinstance(v, list):
            return [str(item) for item in v]
        return []

    def to_labelled_dict(self) -> dict:
        """Return a dict keyed by the human-readable alias labels (for JSON output)."""
        return self.model_dump(by_alias=True)


# Canonical JSON schema dict used in the LLM prompt
EXTRACTION_SCHEMA: dict = {
    "Chief Complaint": "",
    "Presenting Problem": "",
    "Pain Severity": "",
    "Pain Character": "",
    "Pain Triggers": "",
    "Night Pain": "",
    "Pain Duration": "",
    "Pain Radiation": "",
    "Medications": [],
    "Medical History": "",
    "Allergies": "",
    "Dental History": "",
    "Family Members": [],
    "Family Conditions": [],
    "Family Condition Duration": "",
    "Marital Status": "",
    "Diet": "",
    "Sleep": "",
    "Menstruation": "",
    "Brushing Frequency": "",
    "Brush Type": "",
    "Brushing Technique": "",
    "Brushing Duration": "",
    "Brush Change Frequency": "",
    "Smoking": "",
    "Alcohol": "",
    "Nail Biting": "",
}
