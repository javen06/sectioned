import json

from typer.testing import CliRunner

from sectioned.cli import app

RUNNER = CliRunner()


def test_presets_command() -> None:
    result = RUNNER.invoke(app, ["presets"])
    assert result.exit_code == 0
    assert "job_description" in result.stdout


def test_parse_json_flag(tmp_path) -> None:
    source = tmp_path / "job.txt"
    source.write_text("Responsibilities\n- Build tools", encoding="utf-8")

    result = RUNNER.invoke(
        app,
        ["parse", str(source), "--preset", "job_description", "--json"],
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["metadata"]["mode"] == "rules"


def test_parse_output_file(tmp_path) -> None:
    source = tmp_path / "notes.txt"
    output = tmp_path / "notes.md"
    source.write_text("Decisions\n- Approved", encoding="utf-8")

    result = RUNNER.invoke(
        app,
        [
            "parse",
            str(source),
            "--preset",
            "meeting_notes",
            "--format",
            "markdown",
            "--output",
            str(output),
        ],
    )

    assert result.exit_code == 0
    assert "## Decisions" in output.read_text()


def test_batch_mode_rules(tmp_path) -> None:
    source = tmp_path / "jobs.csv"
    output = tmp_path / "parsed.csv"
    source.write_text(
        'description\n"Responsibilities: Build tools"\n',
        encoding="utf-8",
    )

    result = RUNNER.invoke(
        app,
        [
            "batch",
            str(source),
            "--text-column",
            "description",
            "--preset",
            "job_description",
            "--mode",
            "rules",
            "--output",
            str(output),
        ],
    )

    assert result.exit_code == 0
    assert output.exists()


def test_ai_mode_reports_not_implemented(tmp_path) -> None:
    source = tmp_path / "job.txt"
    source.write_text("Responsibilities\n- Build tools", encoding="utf-8")

    result = RUNNER.invoke(
        app,
        ["parse", str(source), "--mode", "ai"],
    )

    assert result.exit_code != 0
    assert "not implemented" in result.output.lower()
