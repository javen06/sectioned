"""Typer command-line interface."""

from pathlib import Path
from typing import Annotated, Literal, cast

import typer

from sectioned.batch import parse_csv
from sectioned.export import to_json, to_markdown
from sectioned.presets import list_presets, split_with_preset

app = typer.Typer(name="sectioned", help="Schema-guided text sectioning.")


def _parse_mode(value: str) -> Literal["rules", "ai", "hybrid"]:
    if value not in {"rules", "ai", "hybrid"}:
        raise typer.BadParameter("Mode must be rules, ai, or hybrid.")
    return cast(Literal["rules", "ai", "hybrid"], value)


@app.command()
def parse(
    file: Annotated[Path, typer.Argument(exists=True, readable=True)],
    preset: Annotated[str, typer.Option("--preset")] = "job_description",
    output_format: Annotated[str, typer.Option("--format")] = "json",
    mode: Annotated[str, typer.Option("--mode")] = "rules",
    as_json: Annotated[bool, typer.Option("--json")] = False,
    output: Annotated[Path | None, typer.Option("--output")] = None,
) -> None:
    """Parse one UTF-8 text file."""
    try:
        result = split_with_preset(
            file.read_text(encoding="utf-8"),
            preset,
            mode=_parse_mode(mode),
        )
    except NotImplementedError as error:
        raise typer.BadParameter(str(error), param_hint="--mode") from error
    selected_format = "json" if as_json else output_format
    rendered = to_markdown(result) if selected_format == "markdown" else to_json(result)
    if output:
        output.write_text(rendered, encoding="utf-8")
        typer.echo(f"Wrote parsed output to {output}")
    else:
        typer.echo(rendered)


@app.command()
def batch(
    csv_file: Annotated[Path, typer.Argument(exists=True, readable=True)],
    text_column: Annotated[str, typer.Option("--text-column")],
    preset: Annotated[str, typer.Option("--preset")],
    output: Annotated[Path | None, typer.Option("--output")] = None,
    mode: Annotated[str, typer.Option("--mode")] = "rules",
) -> None:
    """Parse a CSV column with a built-in preset."""
    try:
        frame = parse_csv(
            str(csv_file),
            text_column,
            preset=preset,
            output_path=str(output) if output else None,
            mode=_parse_mode(mode),
        )
    except NotImplementedError as error:
        raise typer.BadParameter(str(error), param_hint="--mode") from error
    typer.echo(f"Parsed {len(frame)} rows." if output else frame.to_csv(index=False))


@app.command()
def presets() -> None:
    """List available built-in presets."""
    typer.echo("\n".join(list_presets()))


if __name__ == "__main__":
    app()
