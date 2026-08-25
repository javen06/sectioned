"""Structured result export helpers."""

import json

from sectioned.models import StructuredTextResult


def to_json(result: StructuredTextResult, indent: int = 2) -> str:
    """Return the result as a formatted JSON string."""
    return json.dumps(result.model_dump(), indent=indent)


def to_markdown(result: StructuredTextResult) -> str:
    """Return a human-readable Markdown representation."""
    lines: list[str] = []
    values = {key: value for key, value in result.metadata_fields.items() if value}
    if values:
        lines.extend(
            [
                "## Metadata",
                *[
                    f"- **{key.replace('_', ' ').title()}:** {value}"
                    for key, value in values.items()
                ],
                "",
            ]
        )
    for key, value in result.sections.items():
        if not value:
            continue
        lines.append(f"## {key.replace('_', ' ').title()}")
        lines.extend([f"- {item}" for item in value] if isinstance(value, list) else [value])
        lines.append("")
    if result.other:
        lines.extend(["## Other", *[f"- {item}" for item in result.other], ""])
    lines.append(f"**Confidence:** {result.metadata.confidence:.2f}")
    return "\n".join(lines)
