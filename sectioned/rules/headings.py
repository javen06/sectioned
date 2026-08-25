"""Schema-driven heading detection."""

import re

from sectioned.models import SectionSchema


def build_alias_map(schema: SectionSchema) -> dict[str, str]:
    """Build a lowercase heading alias to section-key mapping."""
    return {
        _normalize(alias): key
        for key, definition in schema.sections.items()
        for alias in definition.heading_aliases
    }


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().rstrip(":")).casefold()


def _is_list_item(line: str) -> bool:
    return re.match(r"^\s*(?:[-*>]|\d+[.)]|[a-zA-Z][.)])\s+", line) is not None


def detect_headings(text: str, alias_map: dict[str, str]) -> list[tuple[int, str, str]]:
    """Return line indexes and schema keys for recognized headings."""
    found: list[tuple[int, str, str]] = []
    for index, line in enumerate(text.splitlines()):
        stripped = line.strip()
        if not stripped or len(stripped) > 60 or _is_list_item(stripped):
            continue
        normalized = _normalize(stripped)
        if normalized in alias_map:
            found.append((index, stripped.rstrip(":"), alias_map[normalized]))
    return found
