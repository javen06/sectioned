import pytest

from sectioned.presets import split_with_preset
from sectioned.rules.metadata import extract_metadata


@pytest.mark.parametrize(
    "salary",
    [
        "SGD 4,000 - 6,000 monthly",
        "$4k - $6k",
        "Up to SGD 8,000",
        "4000-6000 per month",
        "SGD 3500/month",
        "Competitive salary",
    ],
)
def test_salary_formats(salary: str) -> None:
    assert extract_metadata(f"Salary: {salary}", ["salary"])["salary"] == salary


def test_company_investment_is_not_salary() -> None:
    text = "Our $17 billion annual investment in technology supports global platforms."
    assert extract_metadata(text, ["salary"])["salary"] is None


def test_context_sensitive_seniority_and_arrangement() -> None:
    text = "Software Engineer\nWorks with senior stakeholders and hybrid cloud systems."
    values = extract_metadata(text, ["seniority", "work_arrangement"])
    assert values == {"seniority": None, "work_arrangement": None}


def test_labelled_internship_takes_precedence_over_full_time_schedule() -> None:
    values = extract_metadata(
        "Title: Software Engineer Internship\nEmployment Type: Internship, Full-time",
        ["employment_type"],
    )
    assert values["employment_type"] == "Internship"


def test_based_in_location_stops_before_sentence_context() -> None:
    values = extract_metadata(
        "The role is based in Singapore and works with teams worldwide.",
        ["location"],
    )
    assert values["location"] == "Singapore"


def test_architect_title_is_detected() -> None:
    values = extract_metadata("Dynamics 365 Solution Architect", ["title"])
    assert values["title"] == "Dynamics 365 Solution Architect"


def test_hybrid_schedule_is_not_a_location() -> None:
    values = extract_metadata(
        "Benefits include a flexible hybrid schedule.",
        ["location"],
    )
    assert values["location"] is None


def test_labelled_metadata() -> None:
    values = extract_metadata(
        "Location: Singapore\nLevel: Senior Engineer\nWork Arrangement: Hybrid",
        ["location", "seniority", "work_arrangement"],
    )
    assert values == {
        "location": "Singapore",
        "seniority": "Senior",
        "work_arrangement": "Hybrid",
    }


def test_extracted_metadata_is_not_duplicated_in_other() -> None:
    result = split_with_preset(
        "Location: Singapore\nResponsibilities\n- Build tools",
        "job_description",
    )

    assert result.metadata_fields["location"] == "Singapore"
    assert result.other == []
