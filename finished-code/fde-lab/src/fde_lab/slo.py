import json
import random
import sys
from dataclasses import dataclass
from pathlib import Path

DAY = 24 * 60  # minutes


@dataclass
class Task:
    minute: int
    right: bool
    seconds: float
    to_person: bool


@dataclass
class Goal:
    name: str
    target: float  # the share of tasks that must be good

    def good(self, t: Task) -> bool:
        return {"right outcome": t.right, "answer in 20 s": t.seconds <= 20, "handled without a person": not t.to_person}[self.name]


GOALS = [Goal("right outcome", 0.97), Goal("answer in 20 s", 0.95), Goal("handled without a person", 0.70)]


def burn(tasks: list[Task], goal: Goal, now: int, window: int) -> float:
    """How fast the error budget goes. 1 means that it lasts exactly to the end of the month."""
    recent = [t for t in tasks if now - window < t.minute <= now]
    if len(recent) < 20:
        return 0  # too few tasks to say anything
    return sum(not goal.good(t) for t in recent) / len(recent) / (1 - goal.target)


def alert(tasks: list[Task], goal: Goal, now: int) -> str:
    """Two windows each: the long one shows that it matters, and the short one shows that it is still going on."""
    if burn(tasks, goal, now, 60) > 10 and burn(tasks, goal, now, 15) > 10:
        return "FAST: wake someone up"
    if burn(tasks, goal, now, 6 * 60) > 3 and burn(tasks, goal, now, 60) > 3:
        return "SLOW: open a ticket"
    return ""


def simulate(days: int = 3, per_hour: int = 120, broken_from: int | None = None, wrong: float = 0.015, broken: float = 0.4,
             seed: int = 16) -> list[Task]:
    rng, out = random.Random(seed), []
    for i in range(days * 24 * per_hour):
        minute = i * 60 // per_hour
        bad = broken if broken_from is not None and minute >= broken_from else wrong
        out.append(Task(minute, rng.random() >= bad, rng.lognormvariate(2.0, 0.5), rng.random() < 0.2))
    return out


if __name__ == "__main__":
    start, share = 2 * DAY, float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
    month = 120 * 24 * 30
    for goal in GOALS:
        print(f"{goal.name:26} target {goal.target:.0%}   budget {round(month * (1 - goal.target)):6,} of {month:,} tasks a month")
    for name, tasks in [("a normal week", simulate()), (f"{share:.0%} wrong from minute {start}", simulate(broken_from=start, broken=share))]:
        first: dict[str, int] = {}
        for now in range(DAY, 3 * DAY, 5):
            for goal in GOALS:
                said = alert(tasks, goal, now)
                if said and (key := f"{goal.name}: {said}") not in first:
                    first[key] = now
        print(f"\n{name}: {'no alert' if not first else ''}")
        for key, now in first.items():
            print(f"   {key}, after {now - start} minutes")
    Path("data/slo.json").write_text(json.dumps([{"goal": g.name, "target": g.target, "burn": round(burn(simulate(), g, 3 * DAY - 1, DAY), 2)} for g in GOALS], indent=1))
