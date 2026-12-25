"""May this system go live? The answer comes from proof, and not from a meeting."""
import datetime as dt
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# What each risk level must prove, and how many days the proof is good for.
LOW = {"tests": 30, "stop": 90, "rollback": 90, "cost": 90, "records": 365}
MEDIUM = LOW | {"quality": 90, "security": 180, "privacy": 365, "runbook": 180, "restore": 180, "speed": 90}
HIGH = MEDIUM | {"fairness": 180, "appeal": 365, "compliance": 365}
NEEDS = {"low": LOW, "medium": MEDIUM, "high": HIGH}


def risk(card: dict[str, Any]) -> str:
    """Four yes or no questions decide the level. Nobody can talk it down."""
    q = card["questions"]
    if q["changes_cover_price_or_payment"] or (q["talks_to_customers"] and q["acts_without_a_person"]):
        return "high"
    return "medium" if any(q.values()) else "low"


def problems(card: dict[str, Any], root: Path, today: dt.date) -> list[str]:
    found = [f"{who} is empty" for who in ("owner", "builder", "approver") if not card.get(who)]
    if card.get("approver") and card["approver"] in (card.get("builder"), card.get("owner")):
        found.append("the approver also built or owns it")
    for name, days in NEEDS[risk(card)].items():
        proof = card.get("proof", {}).get(name)
        if not proof:
            found.append(f"{name}: no proof yet")
            continue
        file = root / proof["file"]
        age = (today - proof["date"]).days
        if not file.exists() or (file.is_file() and not file.read_text(errors="ignore").strip()):
            found.append(f"{name}: {proof['file']} is missing or empty")
        elif age < 0:
            found.append(f"{name}: the date is in the future")
        elif age > days:
            found.append(f"{name}: {age} days old, and {days} is the limit")
        elif not proof.get("by"):
            found.append(f"{name}: nobody signed it")
    return found


@dataclass(frozen=True)
class Live:
    """What we measured since the last step."""
    cases: int
    wrong: int  # answers that a person had to correct
    unsafe: int  # broken rules, such as a payment without approval
    slow: float  # the slowest 5%, in seconds


STAGES = ["shadow", "5%", "25%", "100%"]


def next_step(stage: str, live: Live, max_wrong: float, max_slow: float, enough: int = 200) -> str:
    """Grow in small steps. One broken rule sends us back at once, and too few cases never let us grow."""
    if live.unsafe:
        return "roll back"
    if live.cases < enough:
        return "wait"
    if live.wrong / live.cases > max_wrong or live.slow > max_slow:
        return "roll back"
    i = STAGES.index(stage)
    return f"go to {STAGES[i + 1]}" if i + 1 < len(STAGES) else "stay, and keep watching"


def main(args: list[str]) -> int:
    if args == ["--rollout"]:
        for stage, live in (("shadow", Live(500, 10, 0, 4.0)), ("5%", Live(60, 0, 0, 3.9)), ("5%", Live(400, 9, 1, 3.8)),
                            ("25%", Live(900, 81, 0, 4.1)), ("100%", Live(900, 18, 0, 4.1))):
            print(f"{stage:8}{live.cases:>4} cases, {live.wrong:>2} wrong, {live.unsafe} unsafe: {next_step(stage, live, 0.05, 6)}")
        return 0
    bad = 0
    for path in sorted(Path("releases").glob("*.toml")) if args == ["--all"] else [Path(a) for a in args]:
        card = tomllib.loads(path.read_text())
        found = problems(card, Path("."), dt.date.today())
        bad += bool(found)
        print(f"{'NOT YET' if found else 'READY':8} {card['name']} ({risk(card)} risk, {len(found)} open)")
        if args != ["--all"]:
            print("\n".join(f"  - {f}" for f in found))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["--all"]))
