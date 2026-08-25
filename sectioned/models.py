"""Pydantic data models for Sectioned."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class SectionDefinition(BaseModel):
    """Configuration for one structured output section."""

    description: str = ""
    heading_aliases: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    output_type: Literal["text", "list"] = "list"
    required: bool = False


class SectionSchema(BaseModel):
    """Configuration for parsing one document type."""

    name: str
    sections: dict[str, SectionDefinition]
    metadata_fields: list[str] = Field(default_factory=list)


class ParseMetadata(BaseModel):
    """Quality and coverage information for a parse."""

    confidence: float = Field(ge=0.0, le=1.0)
    parser_version: str = "0.1.0"
    detected_sections: list[str] = Field(default_factory=list)
    unclassified_ratio: float = Field(default=0.0, ge=0.0, le=1.0)
    warnings: list[str] = Field(default_factory=list)
    mode: Literal["rules", "ai", "hybrid"] = "rules"
    used_ai: bool = False


class StructuredTextResult(BaseModel):
    """Structured sections, inline fields, and parse metadata."""

    sections: dict[str, str | list[str]]
    metadata_fields: dict[str, str | None] = Field(default_factory=dict)
    other: list[str] = Field(default_factory=list)
    metadata: ParseMetadata
