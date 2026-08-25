"""Keyword-based fallback classification."""

import re

from sectioned.models import SectionSchema


def _keyword_score(text: str, keywords: list[str]) -> int:
    lowered = text.casefold()
    score = 0
    for keyword in keywords:
        escaped = re.escape(keyword.casefold())
        pattern = rf"(?<!\w){escaped}(?!\w)"
        score += len(re.findall(pattern, lowered))
    return score


def classify_block(
    text: str,
    schema: SectionSchema,
    alias_map: dict[str, str],
) -> str | None:
    """Return the highest-scoring schema section, or None."""
    del alias_map
    scores = {
        key: _keyword_score(text, definition.keywords)
        for key, definition in schema.sections.items()
    }
    best = max(scores, key=scores.get) if scores else None
    return best if best and scores[best] > 0 else None
