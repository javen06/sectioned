from sectioned.export import to_json, to_markdown
from sectioned.presets import split_with_preset


def test_exports() -> None:
    result = split_with_preset("Decisions\n- Approved launch", "meeting_notes")
    assert '"decisions"' in to_json(result)
    assert "## Decisions" in to_markdown(result)
    assert "**Confidence:**" in to_markdown(result)
