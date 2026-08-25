"""CSV batch parsing."""

import json
from pathlib import Path
from typing import Literal

import pandas as pd

from sectioned.engine import split_text
from sectioned.models import SectionSchema
from sectioned.presets import get_preset


def parse_csv(
    input_path: str,
    text_column: str,
    preset: str | None = None,
    schema: SectionSchema | None = None,
    output_path: str | None = None,
    mode: Literal["rules", "ai", "hybrid"] = "rules",
) -> pd.DataFrame:
    """Parse a CSV text column and add structured output columns."""
    selected = get_preset(preset) if preset else schema
    if selected is None:
        raise ValueError("One of preset or schema must be provided.")
    frame = pd.read_csv(input_path)
    if text_column not in frame.columns:
        raise ValueError(f"Column not found: {text_column}")
    results = [
        split_text("" if pd.isna(value) else str(value), selected, mode=mode)
        for value in frame[text_column]
    ]
    for key in selected.sections:
        frame[f"section_{key}"] = [
            json.dumps(result.sections[key])
            if isinstance(result.sections[key], list)
            else result.sections[key]
            for result in results
        ]
    for field in selected.metadata_fields:
        frame[f"metadata_{field}"] = [result.metadata_fields[field] for result in results]
    frame["parse_confidence"] = [result.metadata.confidence for result in results]
    frame["parse_mode"] = [result.metadata.mode for result in results]
    frame["parse_used_ai"] = [result.metadata.used_ai for result in results]
    frame["parse_warnings"] = [json.dumps(result.metadata.warnings) for result in results]
    frame["parse_other"] = [json.dumps(result.other) for result in results]
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(output_path, index=False)
    return frame
