from sectioned.schema import SectionDefinition, SectionSchema


def test_schema_models() -> None:
    definition = SectionDefinition(heading_aliases=["notes"])
    schema = SectionSchema(name="notes", sections={"notes": definition})
    assert definition.output_type == "list"
    assert schema.metadata_fields == []
