from pathlib import Path

import pytest

from sectioned.presets import get_preset, list_presets, split_with_preset

FIXTURES = Path(__file__).parent / "fixtures"


def test_all_seven_presets_exist() -> None:
    assert len(list_presets()) == 7
    assert get_preset("product_description").name == "product_description"


def test_job_preset() -> None:
    result = split_with_preset(
        "Responsibilities\n- Build tools\nRequirements\n- Python required", "job_description"
    )
    assert result.sections["responsibilities"] == ["Build tools"]
    assert result.sections["requirements"] == ["Python required"]


def test_unknown_preset() -> None:
    with pytest.raises(ValueError, match="Available"):
        get_preset("missing")


def test_messy_support_ticket_populates_distinct_sections() -> None:
    text = (FIXTURES / "support_ticket_messy.txt").read_text()
    result = split_with_preset(text, "support_ticket")

    for section in [
        "issue_summary",
        "steps_to_reproduce",
        "expected_behaviour",
        "actual_behaviour",
        "environment",
        "resolution",
    ]:
        assert result.sections[section]


def test_messy_product_description_populates_sections() -> None:
    text = (FIXTURES / "product_description_messy.txt").read_text()
    result = split_with_preset(text, "product_description")

    assert result.sections["headline"]
    assert result.sections["features"]
    assert result.sections["specifications"]
    assert result.sections["pricing"] == "SGD 20."
    assert result.sections["availability"]


def test_scraped_job_description_is_usefully_structured() -> None:
    text = (FIXTURES / "job_description_scraped.txt").read_text()
    result = split_with_preset(text, "job_description")

    assert result.sections["about_company"].startswith("Fictional Trading Labs")
    assert result.metadata_fields["title"] == "Quantitative Trading Internship"
    assert result.metadata_fields["location"] == "Singapore"
    assert result.metadata_fields["employment_type"] == "Internship"
    assert result.metadata_fields["seniority"] is None
    assert result.metadata_fields["salary"] is None
    assert result.sections["benefits"] == [
        "Daily Breakfast",
        "Lunch Allowance",
        "Transport Allowance",
        "Onsite Gym & Workout Classes",
        "Massage Sessions",
        "Social Events",
    ]
    assert result.sections["application_process"]
    assert len(result.sections["requirements"]) >= 6
    assert "Excellent academic background" in result.sections["requirements"]
    assert "Some programming experience is required" in result.sections["requirements"]
    assert "Python, SQL, Java or C++ are a plus" in result.sections["requirements"]
    responsibilities = " ".join(result.sections["responsibilities"])
    assert "Quantitative Traders are responsible" in responsibilities
    assert "Quantitative Traders become experts" in responsibilities
    assert "Quantitative Trading Intern" in responsibilities
    assert "Projects can come from" in responsibilities
    assert 0.45 <= result.metadata.confidence <= 0.80


def test_jpmorgan_style_job_description_regression() -> None:
    text = (FIXTURES / "job_description_jpmorgan_scraped.txt").read_text()
    result = split_with_preset(text, "job_description")

    assert result.metadata_fields["salary"] is None
    assert result.metadata_fields["employment_type"] == "Internship"
    assert result.metadata_fields["title"] == "Software Engineer Internship"

    application_process = " ".join(result.sections["application_process"])
    assert "27 February 2026" in application_process
    assert "HackerRank" in application_process
    assert "coding challenge" in application_process

    requirement_items = result.sections["requirements"]
    assert len(requirement_items) >= 7
    requirements = " ".join(requirement_items)
    for expected in [
        "Pursuing a bachelor's Degree",
        "Available for full time internship",
        "Demonstrated ability to code",
        "Proficiency in developmental toolsets",
        "Familiarity with Big Data or Data Warehousing concepts",
    ]:
        assert expected in requirements
    assert "Demonstrated" not in requirement_items
    assert not any(item.startswith("Required qualifications") for item in requirement_items)
    assert "HackerRank" not in requirements
    assert "application questions" not in requirements

    responsibility_items = result.sections["responsibilities"]
    responsibilities = " ".join(responsibility_items)
    assert "As a Summer Intern" in responsibilities
    assert "help build and optimize digital applications and systems" in responsibilities
    assert "Own projects end-to-end" in responsibilities
    assert "$17 billion annual investment" not in responsibilities
    assert "global technology centres" not in responsibilities
    assert not any(item.startswith("Job responsibilities") for item in responsibility_items)

    preferred = " ".join(result.sections["preferred_qualifications"])
    assert "Application Deadline" not in preferred
    assert "Applications will be reviewed" not in preferred

    role_summary = result.sections["role_summary"]
    assert "developmental toolsets" not in role_summary
    assert "agile methodologies" not in role_summary
    assert "Big Data or Data Warehousing" not in role_summary

    benefits = " ".join(result.sections["benefits"])
    assert "reasonable accommodations" not in benefits
    assert "equal opportunity" not in benefits
    assert 0.55 <= result.metadata.confidence <= 0.85


def test_dynamics_profile_scraped_job_description_regression() -> None:
    text = (FIXTURES / "job_description_dynamics_profile_scraped.txt").read_text()
    result = split_with_preset(text, "job_description")

    responsibility_items = result.sections["responsibilities"]
    requirement_items = result.sections["requirements"]
    responsibilities = " ".join(responsibility_items)
    requirements = " ".join(requirement_items)
    other = " ".join(result.other)

    assert len(responsibility_items) >= 6
    assert len(requirement_items) >= 6
    assert "Lead the architectural design" in responsibilities
    assert "Minimum Bachelor's Degree" in requirements
    assert "Proven expertise in Dynamics 365" in requirements

    for legal_text in ["GDPR", "Privacy Policy", "data collected", "Jazz HR", "PrivacyShield"]:
        assert legal_text not in responsibilities
        assert legal_text not in requirements
        assert legal_text in other

    assert not any(item.startswith("Responsibilities") for item in responsibility_items)
    assert not any(item.startswith("Profile") for item in requirement_items)
    assert 0.45 <= result.metadata.confidence <= 0.85


def test_privacy_notice_before_job_sections_does_not_truncate_content() -> None:
    result = split_with_preset(
        "Privacy Policy: read how we handle applicant data.\n"
        "Responsibilities\n- Build APIs\n"
        "Requirements\n- Python experience",
        "job_description",
    )

    assert result.sections["responsibilities"] == ["Build APIs"]
    assert result.sections["requirements"] == ["Python experience"]
    assert any("Privacy Policy" in item for item in result.other)


def test_legal_notice_does_not_discard_benefits_in_same_block() -> None:
    result = split_with_preset(
        "Benefits\n"
        "Medical insurance\n"
        "Flexible leave\n"
        "We are an equal opportunity employer and provide reasonable accommodation.",
        "job_description",
    )

    assert result.sections["benefits"] == ["Medical insurance", "Flexible leave"]
    assert "equal opportunity employer" in result.sections["about_company"]


def test_lowercase_scraped_responsibilities_are_split() -> None:
    result = split_with_preset(
        "Responsibilities lead architecture develop APIs design workflows provide support\n"
        "Profile minimum degree",
        "job_description",
    )

    assert result.sections["responsibilities"] == [
        "lead architecture",
        "develop APIs",
        "design workflows",
        "provide support",
    ]
