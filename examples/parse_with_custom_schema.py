from sectioned import SectionDefinition, SectionSchema, split_text

schema = SectionSchema(
    name="simple_notes",
    sections={
        "notes": SectionDefinition(heading_aliases=["notes"], output_type="text"),
        "tasks": SectionDefinition(heading_aliases=["tasks"], keywords=["complete"]),
    },
)

print(
    split_text("Notes\nA short update.\nTasks\n- Complete tests", schema).model_dump_json(indent=2)
)
