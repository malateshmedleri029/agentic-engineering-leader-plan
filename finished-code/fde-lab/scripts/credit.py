import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from math import factorial
from pathlib import Path
from typing import Any

import boto3

from fde_lab.team import Documents, process

ROLES = ["facts", "coverage", "damage", "check"]
# What a colleague who does nothing would hand in.
NOTHING: dict[str, dict[str, Any]] = {
    "facts": {"facts": []}, "coverage": {"covered": "unclear", "clause": "", "reason": "nobody looked"},
    "damage": {"estimate": 0, "source": "nobody looked"}, "check": {"problems": []}}


class Only:
    """A model client in which just the named agents work. The others hand in nothing."""
    def __init__(self, working: tuple[str, ...]) -> None:
        self.client, self.working = boto3.client("bedrock-runtime"), working

    def converse(self, **request: Any) -> Any:
        role = request.get("toolConfig", {}).get("toolChoice", {}).get("tool", {}).get("name", "")
        if role in NOTHING and role not in self.working:
            return {"output": {"message": {"role": "assistant", "content": [
                {"toolUse": {"toolUseId": "none", "name": role, "input": NOTHING[role]}}]}},
                "stopReason": "tool_use", "usage": {"inputTokens": 0, "outputTokens": 0}}
        return self.client.converse(**request)


def cases(count: int) -> list[dict[str, Any]]:
    rng, made = random.Random(40), []
    for i in range(count):
        kind = ["easy", "easy", "not covered", "bad sum"][i % 4]
        parts = [rng.randrange(5, 60) * 100 for _ in range(3)]
        total = sum(parts) + (rng.randrange(20, 90) * 100 if kind == "bad sum" else 0)
        cover = "We cover fire and theft." if kind == "not covered" else "We cover sudden water damage from a burst pipe."
        made.append({"kind": kind, "total": total, "right": "ready_for_adjuster" if kind == "easy" else "needs_person", "docs": Documents(
            report=f"Customer {i} called on March {1 + i % 28}. A burst pipe flooded the kitchen.", policy=f"{cover} The deductible is 500 dollars.",
            repair=f"Drying: {parts[0]} dollars. Floor: {parts[1]} dollars. Paint: {parts[2]} dollars. Total: {total} dollars.")})
    return made


def score(working: tuple[str, ...], chosen: list[dict[str, Any]]) -> float:
    """Right status, and for easy claims also the right amount."""
    def ok(case: dict[str, Any]) -> bool:
        file = process("X", case["docs"], Only(working))
        return file.status == case["right"] and (case["kind"] != "easy" or (file.damage is not None and file.damage.estimate == case["total"]))
    with ThreadPoolExecutor(4) as pool:
        return sum(pool.map(ok, chosen)) / len(chosen)


def shapley(value: dict[tuple[str, ...], float]) -> dict[str, float]:
    """The average gain when an agent joins, over every order in which the team could be built."""
    n, out = len(ROLES), {}
    for role in ROLES:
        others = [r for r in ROLES if r != role]
        out[role] = sum(factorial(k) * factorial(n - k - 1) / factorial(n) * (
            value[tuple(r for r in ROLES if r in team or r == role)] - value[tuple(r for r in ROLES if r in team)])
            for k in range(n) for team in combinations(others, k))
    return out


if __name__ == "__main__":
    full = tuple(ROLES)
    if "shapley" in sys.argv:
        chosen = cases(12)
        value = {team: score(team, chosen) for k in range(5) for team in combinations(ROLES, k)}
        for role, share in sorted(shapley(value).items(), key=lambda x: -x[1]):
            print(f"{role:9} {share:+.0%}")
        print(f"sum {value[full] - value[()]:+.0%}: the full team {value[full]:.0%}, nobody {value[()]:.0%}")
        Path("data/shapley.json").write_text(json.dumps({"+".join(k) or "nobody": v for k, v in value.items()}, indent=1))
    else:
        chosen = cases(40)
        base = score(full, chosen)
        print(f"full team {base:.0%}")
        for role in ROLES:
            left = score(tuple(r for r in full if r != role), chosen)
            print(f"without {role:9} {left:.0%}   change {left - base:+.0%}")
