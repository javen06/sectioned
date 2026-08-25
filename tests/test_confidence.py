from sectioned.presets import split_with_preset


def test_clean_scores_higher_than_messy() -> None:
    clean = (
        "Responsibilities\n- Build tools\nRequirements\n- Python required"
        "\nBenefits\n- Medical insurance"
    )
    messy = "Build tools. Something unclear."
    assert (
        split_with_preset(clean, "job_description").metadata.confidence
        > split_with_preset(messy, "job_description").metadata.confidence
    )


def test_confidence_bands() -> None:
    empty = split_with_preset("", "job_description")
    weak = split_with_preset("Build tools. Something unclear.", "job_description")
    usable = split_with_preset(
        "Features: Compact layout. Price: SGD 20. Availability: Next month.",
        "product_description",
    )
    clean = split_with_preset(
        "Responsibilities\n- Build tools\nRequirements\n- Python required"
        "\nBenefits\n- Medical insurance",
        "job_description",
    )

    assert empty.metadata.confidence <= 0.10
    assert 0.20 <= weak.metadata.confidence <= 0.45
    assert 0.45 <= usable.metadata.confidence <= 0.65
    assert 0.65 <= clean.metadata.confidence <= 0.95
    assert clean.metadata.confidence < 1.0
