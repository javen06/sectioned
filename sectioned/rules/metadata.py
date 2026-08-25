"""Deterministic inline metadata extraction."""

import re

METADATA_ALIASES = {
    "title": ["title", "position", "role"],
    "location": ["location", "based in"],
    "salary": ["salary", "compensation", "pay"],
    "employment_type": ["employment type", "job type"],
    "seniority": ["seniority", "level"],
    "work_arrangement": ["work arrangement"],
}

SALARY = re.compile(
    r"(?i)(competitive salary|"
    r"(?:(?:up to\s+)?(?:SGD|USD|GBP|EUR|AUD|CAD|[$£€])\s*"
    r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?k?"
    r"(?:\s*-\s*(?:(?:SGD|USD|GBP|EUR|AUD|CAD|[$£€])\s*)?"
    r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?k?)?"
    r"|(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?k?\s*-\s*"
    r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?k?)"
    r"(?:\s*(?:monthly|annually|per month|per year|/month|/year))?)"
)

SALARY_CONTEXT = re.compile(
    r"(?i)\b(?:salary|compensation|pay|range|monthly|yearly|annually|annual salary|"
    r"hourly|base|remuneration|stipend)\b|(?:SGD|USD|GBP|EUR|AUD|CAD)"
)


def _label(text: str, names: str) -> str | None:
    match = re.search(rf"(?im)^\s*(?:{names})\s*:\s*([^\n]+)", text)
    return match.group(1).strip() if match else None


def _salary(text: str) -> str | None:
    labelled = _label(text, "salary|compensation|pay")
    if labelled:
        match = SALARY.search(labelled)
        return match.group(1).strip() if match else None
    for match in SALARY.finditer(text):
        if match.group(1).casefold() == "competitive salary":
            return match.group(1).strip()
        line_start = text.rfind("\n", 0, match.start()) + 1
        line_end = text.find("\n", match.end())
        line_end = len(text) if line_end == -1 else line_end
        context = text[max(line_start, match.start() - 80) : min(line_end, match.end() + 80)]
        if SALARY_CONTEXT.search(context):
            return match.group(1).strip()
    return None


def _employment(text: str) -> str | None:
    labelled = _label(text, "employment type|job type")
    title = _title(text)
    source = labelled or title or text
    patterns = [
        (r"\b(?:internship|intern)\b", "Internship"),
        (r"\b(?:full[- ]time|permanent)\b", "Full-time"),
        (r"\bpart[- ]time\b", "Part-time"),
        (r"\b(?:contract|fixed[- ]term)\b", "Contract"),
        (r"\bfreelance\b", "Freelance"),
    ]
    for pattern, value in patterns:
        if re.search(pattern, source, re.IGNORECASE):
            return value
    return None


def _seniority(text: str) -> str | None:
    labelled = _label(text, "seniority|level")
    title = _title(text)
    source = labelled or title or ""
    match = re.search(
        r"\b(junior|mid[- ]level|senior|lead|principal|staff|director)\b",
        source,
        re.IGNORECASE,
    )
    return match.group(1).title() if match else None


def _arrangement(text: str) -> str | None:
    labelled = _label(text, "work arrangement")
    source = labelled or text
    patterns = [
        (r"(?im)^\s*(?:fully\s+)?remote\s*$", "Remote"),
        (r"(?im)^\s*hybrid(?:\s*\([^)]*\))?\s*$", "Hybrid"),
        (r"(?im)^\s*(?:on[- ]site|onsite|in[- ]office)\s*$", "On-site"),
    ]
    for pattern, value in patterns:
        if re.search(pattern, source, re.IGNORECASE):
            return value
    return None


def _extract_field(text: str, field: str) -> str | None:
    if field == "location":
        return _label(text, "location|based in") or _based_in(text)
    if field == "salary":
        return _salary(text)
    if field == "employment_type":
        return _employment(text)
    if field == "seniority":
        return _seniority(text)
    if field == "work_arrangement":
        return _arrangement(text)
    if field == "title":
        return _title(text)
    return None


def _based_in(text: str) -> str | None:
    match = re.search(
        r"(?i)\bbased in\s+([A-Z][A-Za-z .-]+?)(?=\s+(?:and|with|working)\b|[;\n]|$)",
        text,
    )
    return match.group(1).strip(" ,.;") if match else None


def _title(text: str) -> str | None:
    labelled = _label(text, "title|position|role")
    if labelled:
        return labelled
    match = re.search(
        r"\b([A-Z][A-Za-z0-9&+/#.-]*(?:\s+[A-Z0-9][A-Za-z0-9&+/#.-]*){1,6}\s+"
        r"(?:Internship|Intern|Engineer|Developer|Manager|Analyst|Director|Architect))"
        r"(?:\s*\([^)]*\))?",
        text,
    )
    return match.group(1).strip() if match else None


def extract_metadata(text: str, fields: list[str]) -> dict[str, str | None]:
    """Extract only the requested supported metadata fields."""
    return {field: _extract_field(text, field) for field in fields}
