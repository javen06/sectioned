# Sectioned

**Sectioned is a schema-guided Python library for turning messy long-form text into clean, structured sections.**

Documents from job boards, support systems, meetings, research, and product teams arrive with inconsistent headings and layouts. Sectioned applies deterministic schemas, heading aliases, keyword rules, bullet parsing, and metadata extraction without LLMs, API keys, internet access, or stored data.

Sectioned is currently rules-first and deterministic. The `ai` and `hybrid`
modes exist as architectural placeholders, but no real AI provider is
implemented. `ai` returns a clear not-implemented error; `hybrid` currently
uses rules only and records a warning.

## Installation

```bash
python -m pip install -e .
```

## Quick start

```python
from sectioned import split_with_preset

result = split_with_preset(text, "job_description")
print(result.model_dump())
```

Custom schemas:

```python
from sectioned import SectionDefinition, SectionSchema, split_text

schema = SectionSchema(
    name="notes",
    sections={
        "actions": SectionDefinition(
            heading_aliases=["actions", "next steps"],
            keywords=["complete", "owner"],
        )
    },
)
result = split_text(text, schema)
```

Inline labels are derived from the active schema's section keys and heading
aliases. This allows messy one-line support tickets, product descriptions, and
custom document schemas to be reconstructed without job-specific rules.

## Presets

Sectioned includes `job_description`, `meeting_notes`, `support_ticket`, `bug_report`, `research_paper`, `product_requirements`, and `product_description`.

## CLI

```bash
sectioned presets
sectioned parse document.txt --preset meeting_notes --mode rules --json
sectioned parse document.txt --preset research_paper --format markdown
sectioned parse document.txt --preset research_paper --format markdown --output paper.md
sectioned batch jobs.csv --text-column description --preset job_description --mode rules
```

## Batch and exports

`sectioned.batch.parse_csv()` retains the original CSV columns and adds:

- `section_<name>` for every schema section
- `metadata_<name>` for every requested metadata field
- `parse_confidence`
- `parse_mode`
- `parse_used_ai`
- `parse_warnings`
- `parse_other`

List sections, warnings, and unclassified items are stored as JSON strings.
`sectioned.export` provides JSON and Markdown output.

## Confidence

Confidence rewards detected sections, bullets, required-section coverage, low
unclassified content, and metadata. Short, mostly unclassified, suspiciously
overclassified, or incomplete documents receive lower scores. Rules-mode
confidence is capped at `0.95`; scores are estimates, not guarantees.

## Limitations

Sectioned is heuristic-based. Messy text fields and inline labels are
supported, but unusual layouts and ambiguous prose may still be misclassified.
Standalone headings remain the most reliable input. Evaluate representative
documents before production use; parsing is not production-perfect.

## Privacy

All parsing is local and deterministic. Sectioned does not upload, collect, or store supplied text.

## Development

```bash
python -m pytest
ruff check .
python examples/parse_single_text.py
```
