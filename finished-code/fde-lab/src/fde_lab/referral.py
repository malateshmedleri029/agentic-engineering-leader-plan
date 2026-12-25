import sys
from typing import Any

from fde_lab.answer import answer
from fde_lab.intake import handle

QUESTIONS = [
    "When must a property risk be referred to a senior underwriter?",
    "Which property risks do we never quote?",
]


def referral_note(email: str, tenant: str, client: Any = None) -> str:
    outcome = handle(email, client)
    s = outcome.submission
    lines = [
        f"# Referral note: {s.insured or 'unknown insured'}",
        f"Suggested route: {outcome.route.replace('_', ' ')}",
        "", "## Why", *[f"- {reason}" for reason in outcome.reasons],
        "", "## Facts from the email",
        *[f"- {name.replace('_', ' ')}: {value}" for name, value in s.model_dump().items() if value is not None],
    ]
    if outcome.route != "ask_broker":
        lines += ["", "## Guideline checks"]
        for question in QUESTIONS:
            result = answer(question, tenant, client)
            lines.append(f"- {question} {result.text}")
            lines += [f"  - [{n}] {result.sources[n]}" for n in dict.fromkeys(result.cited) if n in result.sources]
            lines += [f"  - CHECK THIS: {problem}" for problem in result.problems]
    lines += ["", "Drafted by AI. Decision by: ____________________ (named underwriter)"]
    return "\n".join(lines)


if __name__ == "__main__":
    print(referral_note(sys.stdin.read(), "north"))
