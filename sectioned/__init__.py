"""Public API for Sectioned."""

from sectioned.engine import split_text
from sectioned.presets import split_job_description, split_with_preset
from sectioned.schema import SectionDefinition, SectionSchema, StructuredTextResult

__all__ = [
    "split_text",
    "split_with_preset",
    "split_job_description",
    "SectionDefinition",
    "SectionSchema",
    "StructuredTextResult",
]
