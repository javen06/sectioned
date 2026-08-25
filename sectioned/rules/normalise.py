"""Input text normalization."""

import re
import unicodedata

from sectioned.models import SectionSchema
from sectioned.rules.metadata import METADATA_ALIASES

COMMON_LABELS = {
    "location",
    "salary",
    "compensation",
    "pay",
    "employment type",
    "job type",
    "seniority",
    "level",
    "work arrangement",
    "dates",
    "training",
    "projects",
    "perks",
    "benefits",
    "requirements",
    "responsibilities",
    "the process",
    "about us",
    "about the role",
    "what you'll do",
    "who you are",
    "nice to have",
    "what we offer",
}


def _schema_labels(schema: SectionSchema | None) -> tuple[set[str], set[str]]:
    section_labels = set(COMMON_LABELS)
    metadata_labels: set[str] = set()
    if schema:
        section_labels.update(key.replace("_", " ") for key in schema.sections)
        for definition in schema.sections.values():
            section_labels.update(definition.heading_aliases)
        for field in schema.metadata_fields:
            metadata_labels.update(METADATA_ALIASES.get(field, []))
    return section_labels, metadata_labels


def _alternation(labels: set[str]) -> str:
    ordered = sorted((label for label in labels if label), key=len, reverse=True)
    return "|".join(re.escape(label) for label in ordered)


def insert_schema_label_breaks(text: str, schema: SectionSchema) -> str:
    """Insert structural line breaks using section and metadata labels."""
    return insert_newlines_before_labels(text, schema)


def insert_newlines_before_labels(
    text: str,
    schema: SectionSchema | None = None,
) -> str:
    """Insert line breaks around labels derived from the active schema."""
    section_labels, metadata_labels = _schema_labels(schema)
    all_labels = section_labels | metadata_labels
    if not all_labels:
        return text
    before = re.compile(rf"(?i)(?<!^)(?<!\n)\s+(?=(?:{_alternation(all_labels)})\s*:)")
    separated = before.sub("\n", text)
    section_pattern = re.compile(rf"(?im)^\s*({_alternation(section_labels)})\s*:\s*(?=\S)")
    separated = section_pattern.sub(
        lambda match: f"{match.group(1)}:\n",
        separated,
    )
    return _break_uppercase_aliases(separated, section_labels)


def _break_uppercase_aliases(text: str, labels: set[str]) -> str:
    aliases = _alternation(labels)
    pattern = re.compile(
        rf"(?<!\w)(?P<label>{aliases})(?=\s+[A-Z])",
        re.IGNORECASE,
    )

    def replace(match: re.Match[str]) -> str:
        label = match.group("label")
        return f"\n{label}\n" if label.isupper() else label

    return pattern.sub(replace, text)


def clean_text(text: str, schema: SectionSchema | None = None) -> str:
    """Normalize line endings, spacing, Unicode bullets, and inline labels."""
    if not text:
        return ""
    value = unicodedata.normalize("NFKC", text)
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = value.replace("•", "-").replace("◦", "-")
    value = value.replace("–", "-").replace("—", "-")
    value = insert_newlines_before_labels(value, schema)
    lines = [re.sub(r"[ \t]+$", "", line) for line in value.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
