"""Explainable confidence scoring."""

from sectioned.models import SectionSchema, StructuredTextResult
from sectioned.rules.bullets import is_bullet_block


def _item_count(result: StructuredTextResult) -> int:
    return sum(
        len(value) if isinstance(value, list) else bool(value) for value in result.sections.values()
    )


def _largest_section_ratio(result: StructuredTextResult) -> float:
    counts = [
        len(value) if isinstance(value, list) else int(bool(value))
        for value in result.sections.values()
    ]
    total = sum(counts)
    return max(counts, default=0) / total if total else 0.0


def score_confidence(
    result: StructuredTextResult,
    schema: SectionSchema,
    raw_text: str,
) -> float:
    """Estimate parse quality using bounded, explainable rules."""
    populated = {key for key, value in result.sections.items() if value}
    required = {key for key, value in schema.sections.items() if value.required}
    useful = bool(populated or any(result.metadata_fields.values()))
    if not raw_text.strip():
        return 0.0
    score = 0.20 if useful else 0.05
    score += 0.20 if len(populated) >= 2 else 0.0
    score += 0.10 if len(populated) >= 4 else 0.0
    score += 0.08 if len(result.metadata.detected_sections) >= 2 else 0.0
    score += 0.15 if is_bullet_block(raw_text) else 0.0
    score += 0.15 if required and required.issubset(populated) else 0.0
    score += 0.08 if result.metadata.unclassified_ratio < 0.15 else 0.0
    score += 0.05 if any(result.metadata_fields.values()) else 0.0
    score -= 0.20 if len(result.other) > _item_count(result) else 0.0
    score -= 0.12 if result.metadata.unclassified_ratio > 0.5 else 0.0
    score -= 0.10 if len(raw_text.strip()) < 200 else 0.0
    score -= min(0.16, 0.08 * len(required - populated))
    if _item_count(result) >= 4 and _largest_section_ratio(result) > 0.75:
        score -= 0.10
    if useful:
        score = max(0.20, score)
    ceiling = 0.95 if is_bullet_block(raw_text) else 0.80
    return round(max(0.0, min(ceiling, score)), 2)
