from sectioned import split_with_preset

text = """Decisions
- Approved the launch

Action Items
- Complete the checklist
"""

print(split_with_preset(text, "meeting_notes").model_dump_json(indent=2))
