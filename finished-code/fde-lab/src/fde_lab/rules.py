import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel

from fde_lab.oldnew import START, old

FILE = Path("data/rules.json")


class Example(BaseModel):
    change: dict[str, Any]  # what differs from the standard building
    expect: dict[str, Any]  # what the old system answered


class Rule(BaseModel):
    id: str
    words: str
    examples: list[Example]
    state: Literal["waiting", "accepted", "edited", "rejected"] = "waiting"
    reviewer: str = ""
    reason: str = ""
    decided: str = ""
    passed: int = 0


def load() -> list[Rule]:
    return [Rule(**r) for r in json.loads(FILE.read_text())] if FILE.exists() else []


def save(rules: list[Rule]) -> None:
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps([r.model_dump() for r in rules], indent=1))


def check(rules: list[Rule]) -> None:
    """Ask the old system again. A number on the screen must come from a test, and not from a feeling."""
    for rule in rules:
        rule.passed = sum(old({**START, **e.change}) == e.expect for e in rule.examples)


def decide(rule_id: str, state: str, reviewer: str, reason: str, words: str = "") -> Rule:
    rules = load()
    rule = next(r for r in rules if r.id == rule_id)
    if not reviewer.strip() or (state != "accepted" and not reason.strip()):
        raise ValueError("give your name, and a reason if you change or reject a rule")
    new = Rule.model_validate({**rule.model_dump(), "state": state, "reviewer": reviewer, "reason": reason, "words": words or rule.words,
                               "decided": datetime.now(UTC).isoformat(timespec="seconds")})
    rules[rules.index(rule)] = new
    save(rules)
    if state != "accepted":  # each correction becomes a test for the next version of the agent
        with Path("evals/rule-corrections.jsonl").open("a") as file:
            file.write(json.dumps({"rule": rule.words, "right": new.words if state == "edited" else None, "why": reason, "by": reviewer}) + "\n")
    return new


def progress() -> dict[str, int]:
    rules = load()
    return {"proven": sum(r.state in ("accepted", "edited") and r.passed == len(r.examples) > 0 for r in rules),
            "waiting": sum(r.state == "waiting" for r in rules), "disputed": sum(r.state == "rejected" for r in rules)}


def plant() -> list[str]:
    """Five wrong rules that look right. Can a reviewer find them?"""
    wrong = ["Steel buildings cost more than brick buildings.", "A building over 10,000 square feet pays 35% more without sprinklers.", "Two losses add 40% to the price.",
             "Buildings from before 1980 pay 15% more.", "The lowest price is 500 dollars."]
    looks = Example(change={"SPK": "Y"}, expect=old({**START, "SPK": "Y"}))
    save([*load(), *(Rule(id=f"X{i}", words=w, examples=[looks]) for i, w in enumerate(wrong, 1))])
    return wrong


if __name__ == "__main__":
    if sys.argv[1:] == ["plant"]:
        print("\n".join(plant()))
    listed = load()
    check(listed)
    save(listed)
    print(progress())
    for r in listed:
        print(f"{r.id:4} {r.passed}/{len(r.examples)} examples  {r.state:9} {r.words}")
