"""Built-in schemas and preset parsing helpers."""

from typing import Literal

from sectioned.engine import split_text
from sectioned.models import SectionDefinition as D
from sectioned.models import SectionSchema, StructuredTextResult

JOB_DESCRIPTION_SCHEMA = SectionSchema(
    name="job_description",
    metadata_fields=[
        "title",
        "location",
        "salary",
        "employment_type",
        "seniority",
        "work_arrangement",
    ],
    sections={
        "about_company": D(
            heading_aliases=[
                "about us",
                "about the company",
                "who we are",
                "company overview",
                "our company",
                "about [company]",
                "the company",
                "equal opportunity",
            ],
            keywords=[
                "founded",
                "company",
                "our mission",
                "we are a",
                "our team",
                "team includes",
                "we build",
                "company culture",
                "equal opportunity",
                "reasonable accommodations",
                "non-discrimination",
            ],
            output_type="text",
        ),
        "role_summary": D(
            heading_aliases=[
                "about the role",
                "role overview",
                "the role",
                "overview",
                "job summary",
                "position summary",
                "what this role is about",
                "the position",
                "role description",
                "dates",
                "training",
            ],
            keywords=[
                "looking for",
                "seeking",
                "you will be responsible",
                "this role",
                "the position",
                "join our",
                "internship",
                "training",
                "program",
            ],
            output_type="text",
        ),
        "responsibilities": D(
            heading_aliases=[
                "responsibilities",
                "key responsibilities",
                "duties",
                "what you'll do",
                "what you will do",
                "your role",
                "in this role",
                "day to day",
                "day-to-day",
                "job duties",
                "job responsibilities",
                "scope of work",
                "your responsibilities",
                "what does the role involve",
                "projects",
            ],
            keywords=[
                "build",
                "develop",
                "maintain",
                "design",
                "implement",
                "collaborate",
                "manage",
                "support",
                "analyse",
                "analyze",
                "deliver",
                "lead",
                "own",
                "drive",
                "create",
                "write",
                "work with",
                "responsible for",
            ],
            required=True,
        ),
        "requirements": D(
            heading_aliases=[
                "requirements",
                "what we're looking for",
                "what we are looking for",
                "qualifications",
                "minimum qualifications",
                "required skills",
                "required experience",
                "must have",
                "you should have",
                "who you are",
                "you have",
                "what you bring",
                "you will need",
                "essential skills",
                "profile",
                "required qualifications, capabilities, and skills",
            ],
            keywords=[
                "experience with",
                "proficient in",
                "knowledge of",
                "ability to",
                "strong understanding",
                "bachelor",
                "degree",
                "diploma",
                "years of experience",
                "must have",
                "required",
                "you have",
                "hands-on experience",
                "pursuing a bachelor",
                "available for full time internship",
                "programming languages",
                "understanding of software skills",
                "proficiency in developmental toolsets",
                "basic knowledge of industry-wide technology trends",
                "exposure to agile methodologies",
                "familiarity with big data",
                "data warehousing concepts",
            ],
            required=True,
        ),
        "preferred_qualifications": D(
            heading_aliases=[
                "preferred qualifications",
                "nice to have",
                "bonus points",
                "good to have",
                "preferred skills",
                "advantageous",
                "it would be great if",
                "desirable",
                "preferred",
                "plus if you have",
                "bonus",
                "preferred qualifications, capabilities, and skills",
            ],
            keywords=[
                "preferred",
                "nice to have",
                "bonus",
                "advantage",
                "plus",
                "desirable",
                "ideally",
                "great if",
            ],
        ),
        "benefits": D(
            heading_aliases=[
                "benefits",
                "perks",
                "what we offer",
                "compensation and benefits",
                "why join us",
                "rewards",
                "employee benefits",
                "what you get",
                "our benefits",
                "the perks",
                "perks",
            ],
            keywords=[
                "allowance",
                "insurance",
                "leave",
                "bonus",
                "medical",
                "dental",
                "hybrid",
                "remote",
                "flexible",
                "transport",
                "equity",
                "stock",
                "annual leave",
                "health",
                "wellness",
                "gym",
                "learning budget",
            ],
        ),
        "application_process": D(
            heading_aliases=[
                "how to apply",
                "application process",
                "hiring process",
                "interview process",
                "the process",
                "next steps",
                "selection process",
                "application deadline",
                "what's next?",
                "what's next",
            ],
            keywords=[
                "apply",
                "application",
                "applications will be reviewed",
                "interview",
                "assessment",
                "shortlist",
                "get in touch",
                "send your",
                "after you confirm your application",
                "next step of the process",
                "hackerrank",
                "coding challenge",
                "submit your application",
                "resume",
                "application questions",
                "programs will close as positions are filled",
            ],
        ),
    },
)


def _schema(name: str, definitions: dict[str, tuple[list[str], list[str], str]]) -> SectionSchema:
    return SectionSchema(
        name=name,
        sections={
            key: D(heading_aliases=aliases, keywords=keywords, output_type=output)
            for key, (aliases, keywords, output) in definitions.items()
        },
    )


MEETING_NOTES_SCHEMA = _schema(
    "meeting_notes",
    {
        "agenda": (["agenda", "topics", "items to cover"], ["discuss", "cover", "agenda"], "list"),
        "discussion": (["discussion", "notes", "summary"], ["discussed", "mentioned"], "text"),
        "decisions": (
            ["decisions", "agreed", "resolved"],
            ["decided", "agreed", "approved"],
            "list",
        ),
        "action_items": (
            ["action items", "actions", "next steps", "to do"],
            ["assign", "complete", "owner", "deadline"],
            "list",
        ),
        "owners": (["owners", "assignees", "responsible"], ["assigned to", "owner"], "list"),
        "deadlines": (
            ["deadlines", "due dates", "timeline"],
            ["due", "deadline", "eod", "eow"],
            "list",
        ),
    },
)
SUPPORT_TICKET_SCHEMA = _schema(
    "support_ticket",
    {
        "issue_summary": (
            ["issue", "summary", "problem", "subject"],
            ["error", "broken", "not working"],
            "text",
        ),
        "steps_to_reproduce": (
            ["steps to reproduce", "reproduction steps", "repro steps"],
            ["click", "navigate", "open", "run"],
            "list",
        ),
        "expected_behaviour": (
            ["expected behaviour", "expected behavior", "expected result"],
            ["expect", "should"],
            "text",
        ),
        "actual_behaviour": (
            ["actual behaviour", "actual behavior", "what happens"],
            ["instead", "actually", "seeing"],
            "text",
        ),
        "environment": (
            ["environment", "system info", "platform"],
            ["version", "browser", "python"],
            "list",
        ),
        "resolution": (
            ["resolution", "fix", "solution", "workaround"],
            ["fixed", "resolved", "workaround"],
            "text",
        ),
    },
)
BUG_REPORT_SCHEMA = _schema(
    "bug_report",
    {
        "summary": (["summary", "bug", "issue"], ["bug", "failure", "error"], "text"),
        "severity": (
            ["severity", "priority", "impact"],
            ["critical", "high", "medium", "low"],
            "text",
        ),
        "steps_to_reproduce": (
            ["steps to reproduce", "repro steps"],
            ["click", "open", "run"],
            "list",
        ),
        "expected_behaviour": (
            ["expected behaviour", "expected behavior"],
            ["expected", "should"],
            "text",
        ),
        "actual_behaviour": (
            ["actual behaviour", "actual behavior"],
            ["instead", "observed"],
            "text",
        ),
        "environment": (["environment", "system info"], ["version", "browser", "os"], "list"),
        "component": (["component", "module", "area"], ["component", "module", "service"], "text"),
        "resolution": (
            ["resolution", "fix", "workaround"],
            ["fixed", "patch", "workaround"],
            "text",
        ),
    },
)
RESEARCH_PAPER_SCHEMA = _schema(
    "research_paper",
    {
        "abstract": (["abstract", "summary"], ["this paper", "this study"], "text"),
        "introduction": (["introduction", "background"], ["problem", "challenge"], "text"),
        "methods": (
            ["methods", "methodology", "approach"],
            ["we used", "dataset", "model"],
            "text",
        ),
        "results": (
            ["results", "findings", "evaluation"],
            ["accuracy", "performance", "score"],
            "text",
        ),
        "discussion": (["discussion", "analysis"], ["suggests", "limitation"], "text"),
        "conclusion": (
            ["conclusion", "conclusions", "future work"],
            ["conclude", "in conclusion"],
            "text",
        ),
        "references": (["references", "bibliography"], [], "list"),
    },
)
PRODUCT_REQUIREMENTS_SCHEMA = _schema(
    "product_requirements",
    {
        "overview": (["overview", "summary"], ["product", "overview"], "text"),
        "problem_statement": (["problem statement", "problem"], ["problem", "pain point"], "text"),
        "goals": (["goals", "objectives"], ["goal", "increase", "reduce"], "list"),
        "non_goals": (["non-goals", "non goals"], ["not included", "will not"], "list"),
        "user_stories": (["user stories", "use cases"], ["as a", "i want"], "list"),
        "requirements": (
            ["requirements", "functional requirements"],
            ["must", "shall", "required"],
            "list",
        ),
        "out_of_scope": (["out of scope", "excluded"], ["out of scope", "excluded"], "list"),
        "open_questions": (["open questions", "questions"], ["question", "tbd", "unknown"], "list"),
    },
)
PRODUCT_DESCRIPTION_SCHEMA = _schema(
    "product_description",
    {
        "headline": (["headline", "product name", "title"], ["introducing", "new"], "text"),
        "features": (["features", "key features", "highlights"], ["feature", "includes"], "list"),
        "specifications": (
            ["specifications", "specs", "details"],
            ["size", "weight", "material"],
            "list",
        ),
        "target_audience": (
            ["target audience", "who it is for", "ideal for"],
            ["ideal for", "designed for"],
            "text",
        ),
        "pricing": (["pricing", "price", "plans"], ["price", "$", "sgd"], "text"),
        "availability": (
            ["availability", "where to buy", "release"],
            ["available", "ships", "release"],
            "text",
        ),
    },
)

PRESET_REGISTRY = {
    schema.name: schema
    for schema in [
        JOB_DESCRIPTION_SCHEMA,
        MEETING_NOTES_SCHEMA,
        SUPPORT_TICKET_SCHEMA,
        BUG_REPORT_SCHEMA,
        RESEARCH_PAPER_SCHEMA,
        PRODUCT_REQUIREMENTS_SCHEMA,
        PRODUCT_DESCRIPTION_SCHEMA,
    ]
}


def get_preset(name: str) -> SectionSchema:
    """Return the SectionSchema for the named preset."""
    if name not in PRESET_REGISTRY:
        raise ValueError(f"Unknown preset '{name}'. Available: {list(PRESET_REGISTRY)}")
    return PRESET_REGISTRY[name]


def list_presets() -> list[str]:
    """Return available preset names."""
    return list(PRESET_REGISTRY)


def split_with_preset(
    text: str,
    preset: str,
    mode: Literal["rules", "ai", "hybrid"] = "rules",
) -> StructuredTextResult:
    """Parse text using a named built-in preset schema."""
    return split_text(text, get_preset(preset), mode=mode)


def split_job_description(
    text: str,
    mode: Literal["rules", "ai", "hybrid"] = "rules",
) -> StructuredTextResult:
    """Parse text using the job-description schema."""
    return split_with_preset(text, "job_description", mode=mode)
