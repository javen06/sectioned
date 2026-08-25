from sectioned import SectionDefinition, SectionSchema, split_text


def schema() -> SectionSchema:
    return SectionSchema(
        name="test",
        sections={
            "summary": SectionDefinition(
                heading_aliases=["summary"], keywords=["overview"], output_type="text"
            ),
            "actions": SectionDefinition(
                heading_aliases=["actions"], keywords=["complete"], required=True
            ),
        },
    )


def test_heading_parse_and_all_keys() -> None:
    result = split_text("Summary\nAn overview.\n\nActions\n- Complete tests", schema())
    assert result.sections == {"summary": "An overview.", "actions": ["Complete tests"]}


def test_fallback_and_other() -> None:
    result = split_text("Complete the report\nUnrelated words", schema())
    assert result.sections["actions"] == ["Complete the report"]
    assert result.other == ["Unrelated words"]


def test_empty_and_short_are_safe() -> None:
    assert split_text("", schema()).metadata.confidence == 0.0
    assert split_text("tiny", schema()).metadata.confidence <= 0.1


def test_inline_section_labels_become_headings() -> None:
    inline_schema = SectionSchema(
        name="inline",
        sections={
            "summary": SectionDefinition(
                heading_aliases=["about the role"],
                output_type="text",
            ),
            "actions": SectionDefinition(
                heading_aliases=["responsibilities"],
            ),
        },
    )
    result = split_text(
        "About the Role: An overview. Responsibilities: Complete tests",
        inline_schema,
    )

    assert result.sections["summary"] == "An overview."
    assert result.sections["actions"] == ["Complete tests"]


def test_custom_schema_drives_inline_labels() -> None:
    custom = SectionSchema(
        name="incident",
        sections={
            "root_cause": SectionDefinition(
                heading_aliases=["root cause"],
                output_type="text",
            ),
            "remediation": SectionDefinition(
                heading_aliases=["remediation plan"],
                output_type="text",
            ),
        },
    )
    result = split_text(
        "Root Cause: A stale cache. Remediation Plan: Clear it.",
        custom,
    )

    assert result.sections["root_cause"] == "A stale cache."
    assert result.sections["remediation"] == "Clear it."
