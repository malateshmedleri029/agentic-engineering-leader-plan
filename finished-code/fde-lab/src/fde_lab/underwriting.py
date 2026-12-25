from typing import Any

from strands import tool

GUIDELINES = {
    "sprinklers": "G-12: Warehouses over 20,000 sq ft need sprinklers. Without them, decline.",
    "wood": "G-15: Wood-frame buildings are accepted up to $2 million insured value. Above that, refer.",
    "flood": "G-21: Property within 1 mile of a river must be referred to a senior underwriter.",
    "losses": "G-30: More than two losses in five years must be referred.",
}
REQUIRED = ["insured", "address", "square_feet", "construction", "insured_value", "losses_5yr"]


def find_guideline(topic: str) -> str:
    for key, text in GUIDELINES.items():
        if key in topic.lower():
            return text
    return "No guideline found. Topics: " + ", ".join(GUIDELINES)


def find_missing(submission: dict[str, Any]) -> list[str]:
    return [name for name in REQUIRED if submission.get(name) in (None, "")]


@tool
def get_guideline(topic: str) -> str:
    """Look up one underwriting guideline by topic: sprinklers, wood, flood or losses."""
    return find_guideline(topic)


@tool
def missing_facts(submission: dict[str, Any]) -> list[str]:
    """List the required facts that are missing from a submission. Use before giving any opinion."""
    return find_missing(submission)
