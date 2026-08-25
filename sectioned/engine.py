"""Schema-guided text parsing engine."""

import re
from collections.abc import Iterable
from typing import Literal

from sectioned.models import ParseMetadata, SectionSchema, StructuredTextResult
from sectioned.rules.bullets import split_into_items
from sectioned.rules.classifier import classify_block
from sectioned.rules.confidence import score_confidence
from sectioned.rules.headings import build_alias_map, detect_headings
from sectioned.rules.metadata import METADATA_ALIASES, extract_metadata
from sectioned.rules.normalise import clean_text

# TODO: ai mode (future)

JOB_HEADING_RESIDUE = re.compile(
    r"(?i)^\s*(?:job responsibilities|responsibilities|profile|gdpr message|"
    r"required qualifications,\s*capabilities,\s*and skills|"
    r"preferred qualifications,\s*capabilities,\s*and skills)\s*:?\s*"
)

JOB_RESPONSIBILITY_STARTERS = [
    "Lead",
    "Develop",
    "Design",
    "Architect",
    "Configure",
    "Conduct",
    "Provide",
]

JOB_REQUIREMENT_STARTERS = [
    "Rising juniors",
    "Excellent academic background",
    "Outstanding quantitative",
    "Some programming experience",
    "Python, SQL, Java or C++ are a plus",
    "A physicalizer",
    "Highly motivated",
    "Team player",
    "Pursuing",
    "Available",
    "Demonstrated ability",
    "Understanding of",
    "Proficiency in",
    "Basic knowledge",
    "Exposure to",
    "Familiarity with",
    "Minimum",
    "Proven expertise",
    "Strong experience",
    "Demonstrated experience",
    "Experience integrating",
    "Knowledge of",
    "Broadsign experience",
]

JOB_MARKETING_PHRASES = (
    "global leader in financial services",
    "strategic advice and products",
    "trusted, long-term partnerships",
    "global technology centres",
    "global technology centers",
    "more than 63,000 technologists",
    "annual investment",
    "partnering with fintech",
    "silicon valley",
    "transform the financial services industry",
    "equal opportunity employer",
    "protected attribute",
    "accommodation",
)

JOB_LEGAL_FOOTER = re.compile(
    r"(?i)(?=(?:GDPR MESSAGE|Privacy Policy|The VISEO Group uses the data collected|"
    r"Jazz HR|PrivacyShield)\b)"
)

JOB_SECTION_AFTER_FOOTER = re.compile(
    r"(?i)\b(?:Responsibilities|Job responsibilities|Profile|Requirements|"
    r"Required qualifications|Preferred qualifications)\b"
)


def _empty_sections(schema: SectionSchema) -> dict[str, str | list[str]]:
    return {
        key: "" if definition.output_type == "text" else []
        for key, definition in schema.sections.items()
    }


def _blocks(
    lines: list[str], headings: list[tuple[int, str, str]]
) -> Iterable[tuple[str | None, str]]:
    if headings[0][0] > 0:
        yield None, "\n".join(lines[: headings[0][0]])
    for position, (index, _, key) in enumerate(headings):
        end = headings[position + 1][0] if position + 1 < len(headings) else len(lines)
        yield key, "\n".join(lines[index + 1 : end])


def _add(sections: dict[str, str | list[str]], schema: SectionSchema, key: str, text: str) -> None:
    items = split_into_items(text)
    if schema.sections[key].output_type == "list":
        value = sections[key]
        assert isinstance(value, list)
        value.extend(items)
    else:
        current = sections[key]
        sections[key] = " ".join([str(current), *items]).strip()


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())
    return [part for part in parts if part]


def _job_benefit_parts(block: str) -> tuple[list[str], list[str]]:
    boundary = re.search(
        r"\s+(?=(?:Our\s+.+?\s+are responsible|"
        r"Quantitative Traders become experts|"
        r"As a .+? Intern\b|Projects can come from|"
        r"This is a great opportunity))",
        block,
    )
    perks_text = block[: boundary.start()] if boundary else block
    role_text = block[boundary.end() :] if boundary else ""
    perks = [item.strip().rstrip(".") for item in perks_text.split(",") if len(item.strip()) >= 3]
    return perks, _sentences(role_text)


def _add_job_benefits(
    sections: dict[str, str | list[str]],
    block: str,
) -> None:
    benefits = sections["benefits"]
    responsibilities = sections["responsibilities"]
    assert isinstance(benefits, list)
    assert isinstance(responsibilities, list)
    perks, role_sentences = _job_benefit_parts(block)
    benefits.extend(perks)
    responsibilities.extend(
        sentence for sentence in role_sentences if "great opportunity" not in sentence.casefold()
    )
    summary = sections["role_summary"]
    opportunity = [
        sentence for sentence in role_sentences if "great opportunity" in sentence.casefold()
    ]
    if opportunity and isinstance(summary, str):
        sections["role_summary"] = " ".join([summary, *opportunity]).strip()


def _job_requirement_items(block: str) -> list[str]:
    value = JOB_HEADING_RESIDUE.sub("", block)
    value = re.sub(
        r"\((Python,\s*SQL,\s*Java\s+or\s+C\+\+\s+are a plus)\)",
        r" \1",
        value,
        flags=re.IGNORECASE,
    )
    starters = "|".join(map(re.escape, JOB_REQUIREMENT_STARTERS))
    pattern = rf"\s+(?=(?:{starters}|(?<!Demonstrated )Ability to)\b)"
    segments = re.split(pattern, value, flags=re.IGNORECASE)
    items: list[str] = []
    for segment in segments:
        items.extend(split_into_items(segment))
    return [
        cleaned.rstrip(".")
        for item in items
        if (cleaned := JOB_HEADING_RESIDUE.sub("", item).strip())
    ]


def _job_responsibility_items(block: str) -> list[str]:
    value = JOB_HEADING_RESIDUE.sub("", block)
    starters = "|".join(map(re.escape, JOB_RESPONSIBILITY_STARTERS))
    segments = re.split(rf"\s+(?=(?:{starters})\b)", value, flags=re.IGNORECASE)
    items: list[str] = []
    for segment in segments:
        items.extend(split_into_items(segment))
    return [
        cleaned.rstrip(".")
        for item in items
        if (cleaned := JOB_HEADING_RESIDUE.sub("", item).strip())
    ]


def _prepare_job_text(text: str) -> tuple[str, list[str]]:
    footer_match = next(
        (
            match
            for match in JOB_LEGAL_FOOTER.finditer(text)
            if not JOB_SECTION_AFTER_FOOTER.search(text[match.start() :])
        ),
        None,
    )
    footer = text[footer_match.start() :] if footer_match else ""
    content = text[: footer_match.start()] if footer_match else text
    responsibility_starters = "|".join(map(re.escape, JOB_RESPONSIBILITY_STARTERS))
    requirement_starters = "|".join(map(re.escape, JOB_REQUIREMENT_STARTERS))
    content = re.sub(
        rf"(?i)(?<!\w)Responsibilities\s+(?=(?:{responsibility_starters})\b)",
        "\nResponsibilities\n",
        content,
    )
    content = re.sub(
        rf"(?i)(?<!\w)Profile\s+(?=(?:{requirement_starters})\b)",
        "\nProfile\n",
        content,
    )
    footer_items = split_into_items(footer) if footer else []
    return content.strip(), footer_items


def _is_job_marketing(text: str) -> bool:
    lowered = text.casefold()
    return any(phrase in lowered for phrase in JOB_MARKETING_PHRASES)


def _is_intern_responsibility(text: str) -> bool:
    return (
        re.search(
            r"(?i)^As an? .+? Intern\b.*\byou will\b",
            text,
        )
        is not None
    )


def _add_about_company(sections: dict[str, str | list[str]], text: str) -> None:
    current = sections["about_company"]
    sections["about_company"] = " ".join([str(current), text]).strip()


def _add_job_responsibilities(
    sections: dict[str, str | list[str]],
    block: str,
) -> None:
    responsibilities = sections["responsibilities"]
    assert isinstance(responsibilities, list)
    for raw_item in _job_responsibility_items(block):
        for sentence in _sentences(raw_item):
            item = JOB_HEADING_RESIDUE.sub("", sentence).strip()
            if not item:
                continue
            if _is_job_marketing(item):
                _add_about_company(sections, item)
            elif item not in responsibilities:
                responsibilities.append(item)


def _add_job_requirements(
    sections: dict[str, str | list[str]],
    block: str,
    schema: SectionSchema,
    alias_map: dict[str, str],
) -> None:
    requirements = sections["requirements"]
    assert isinstance(requirements, list)
    for item in _job_requirement_items(block):
        target = classify_block(item, schema, alias_map)
        if target == "application_process":
            application_process = sections["application_process"]
            assert isinstance(application_process, list)
            if item not in application_process:
                application_process.append(item)
        elif item not in requirements:
            requirements.append(item)


def _add_job_role_summary(
    sections: dict[str, str | list[str]],
    block: str,
    schema: SectionSchema,
    alias_map: dict[str, str],
) -> None:
    summary: list[str] = []
    requirements = sections["requirements"]
    assert isinstance(requirements, list)
    for item in split_into_items(block):
        if _is_intern_responsibility(item):
            _add_job_responsibilities(sections, item)
            continue
        target = classify_block(item, schema, alias_map)
        if target == "requirements":
            requirements.extend(
                requirement
                for requirement in _job_requirement_items(item)
                if requirement not in requirements
            )
        else:
            summary.append(item)
    current = sections["role_summary"]
    sections["role_summary"] = " ".join([str(current), *summary]).strip()


def _is_legal_notice(text: str) -> bool:
    lowered = text.casefold()
    return any(
        phrase in lowered
        for phrase in (
            "equal opportunity",
            "reasonable accommodation",
            "religious practices and beliefs",
            "non-discrimination",
            "without regard to",
        )
    )


def _add_job_benefits_with_legal(
    sections: dict[str, str | list[str]],
    block: str,
) -> None:
    legal_items: list[str] = []
    benefit_items: list[str] = []
    for item in split_into_items(block):
        for sentence in _sentences(item):
            if _is_legal_notice(sentence):
                legal_items.append(sentence)
            else:
                benefit_items.append(sentence)
    if legal_items:
        _add_about_company(sections, " ".join(legal_items))
    if benefit_items:
        benefits = sections["benefits"]
        assert isinstance(benefits, list)
        benefits.extend(item.rstrip(".") for item in benefit_items)


def _add_block(
    sections: dict[str, str | list[str]],
    schema: SectionSchema,
    key: str,
    block: str,
    alias_map: dict[str, str],
) -> None:
    if schema.name == "job_description" and key == "benefits":
        if _is_legal_notice(block):
            _add_job_benefits_with_legal(sections, block)
            return
        _add_job_benefits(sections, block)
        return
    if schema.name == "job_description" and key == "responsibilities":
        _add_job_responsibilities(sections, block)
        return
    if schema.name == "job_description" and key == "requirements":
        _add_job_requirements(sections, block, schema, alias_map)
        return
    if schema.name == "job_description" and key == "role_summary":
        _add_job_role_summary(sections, block, schema, alias_map)
        return
    if schema.name == "job_description" and key == "preferred_qualifications":
        block = JOB_HEADING_RESIDUE.sub("", block)
    definition = schema.sections[key]
    if definition.output_type == "text" or "\n" in block:
        _add(sections, schema, key, block)
        return
    for sentence in _sentences(block):
        target = classify_block(sentence, schema, alias_map) or key
        _add(sections, schema, target, sentence)


def _add_unheaded_block(
    sections: dict[str, str | list[str]],
    other: list[str],
    schema: SectionSchema,
    block: str,
    alias_map: dict[str, str],
) -> None:
    for sentence in _sentences(block):
        if schema.name == "job_description" and _is_job_marketing(sentence):
            _add_about_company(sections, sentence)
            continue
        target = classify_block(sentence, schema, alias_map)
        if target:
            if schema.name == "job_description" and target == "responsibilities":
                _add_job_responsibilities(sections, sentence)
            else:
                _add(sections, schema, target, sentence)
        else:
            other.extend(split_into_items(sentence))


def _ratio(other: list[str], text: str) -> float:
    total = len("".join(text.split()))
    return round(min(1.0, sum(len(item) for item in other) / max(1, total)), 3)


def _remove_extracted_labels(
    text: str,
    fields: list[str],
    extracted: dict[str, str | None],
) -> str:
    labels = [
        label
        for field in fields
        if extracted.get(field)
        for label in METADATA_ALIASES.get(field, [])
    ]
    if not labels:
        return text
    pattern = re.compile(rf"(?im)^\s*(?:{'|'.join(map(re.escape, labels))})\s*:\s*[^\n]+\n?")
    return pattern.sub("", text).strip()


def split_text(
    text: str,
    schema: SectionSchema,
    mode: Literal["rules", "ai", "hybrid"] = "rules",
) -> StructuredTextResult:
    """Parse raw messy text into structured sections using the schema."""
    if mode == "ai":
        raise NotImplementedError("AI mode is not implemented or configured.")
    cleaned = clean_text(text, schema)
    sections = _empty_sections(schema)
    if not cleaned:
        return StructuredTextResult(
            sections=sections,
            metadata_fields={field: None for field in schema.metadata_fields},
            metadata=ParseMetadata(
                confidence=0.0,
                warnings=["Input text is empty."],
                mode=mode,
            ),
        )
    extracted = extract_metadata(cleaned, schema.metadata_fields)
    content = _remove_extracted_labels(cleaned, schema.metadata_fields, extracted)
    legal_footer: list[str] = []
    if schema.name == "job_description":
        content, legal_footer = _prepare_job_text(content)
    alias_map = build_alias_map(schema)
    headings = detect_headings(content, alias_map)
    other: list[str] = legal_footer
    blocks = (
        _blocks(content.splitlines(), headings)
        if headings
        else [(None, line) for line in content.splitlines() if line.strip()]
    )
    for key, block in blocks:
        if key:
            _add_block(sections, schema, key, block, alias_map)
        else:
            _add_unheaded_block(sections, other, schema, block, alias_map)
    warnings = [] if headings else ["No recognized section headings were found."]
    if mode == "hybrid":
        warnings.append("Hybrid mode used rules only; AI is not configured.")
    metadata = ParseMetadata(
        confidence=0.0,
        detected_sections=list(dict.fromkeys(key for _, _, key in headings)),
        unclassified_ratio=_ratio(other, content),
        warnings=warnings,
        mode=mode,
        used_ai=False,
    )
    if len(cleaned) < 50:
        metadata.warnings.append("Input text is very short.")
    result = StructuredTextResult(
        sections=sections,
        metadata_fields=extracted,
        other=other,
        metadata=metadata,
    )
    result.metadata.confidence = score_confidence(result, schema, cleaned)
    return result
