"""List item detection and splitting."""

import re

BULLET = re.compile(r"^\s*(?:[-*>]+|\d+[.)]|[A-Za-z][.)])\s*")


def _clean_item(item: str) -> str:
    value = BULLET.sub("", item.strip())
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) < 80 and not re.search(r"[.!?]$", value):
        value = value.rstrip(";,")
    return value


def split_into_items(text: str) -> list[str]:
    """Split bullets, numbered lists, or newline-separated content."""
    lines = [line for line in text.splitlines() if line.strip()]
    items = lines if len(lines) > 1 else [text]
    cleaned = [_clean_item(item) for item in items]
    return [item for item in cleaned if len(item) >= 3]


def is_bullet_block(text: str) -> bool:
    """Return True when any line has a recognized list marker."""
    return any(BULLET.match(line) for line in text.splitlines())
