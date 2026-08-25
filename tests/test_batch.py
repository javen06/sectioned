import json

from sectioned.batch import parse_csv


def test_parse_csv(tmp_path) -> None:
    source = tmp_path / "jobs.csv"
    source.write_text('text\n"Responsibilities\n- Build tools"\n', encoding="utf-8")
    frame = parse_csv(str(source), "text", preset="job_description")
    assert json.loads(frame.loc[0, "section_responsibilities"]) == ["Build tools"]
    assert "parse_warnings" in frame
    assert frame.loc[0, "parse_mode"] == "rules"
    assert not bool(frame.loc[0, "parse_used_ai"])
