import json
import random
import sys
import time
from pathlib import Path
from typing import Any

import boto3
from pydantic import BaseModel

from fde_lab.claimfile import Coverage, Damage
from fde_lab.stats import compare, interval
from fde_lab.team import Documents, fill, process


class Decision(BaseModel):
    coverage: Coverage
    damage: Damage
    problems: list[str]
    message: str


class Meter:
    """Counts tokens for any design."""
    def __init__(self) -> None:
        self.client, self.tokens = boto3.client("bedrock-runtime"), 0

    def converse(self, **request: Any) -> Any:
        reply = self.client.converse(**request)
        self.tokens += reply["usage"]["inputTokens"] + reply["usage"]["outputTokens"]
        return reply


def cases() -> list[dict[str, Any]]:
    rng, made = random.Random(60), []
    for i in range(60):
        kind = ["easy", "unclear", "conflict"][i % 3]
        parts = [rng.randrange(5, 60) * 100 for _ in range(3)]
        total = sum(parts) + (rng.randrange(20, 90) * 100 if kind == "conflict" else 0)
        cover = "We cover sudden water damage from a burst pipe." if kind != "unclear" else "We cover fire and theft at the insured address."
        made.append({"id": f"T-{i}", "kind": kind, "right": "ready_for_adjuster" if kind == "easy" else "needs_person", "docs": Documents(
            report=f"Customer {i} called on March {1 + i % 28}. A burst pipe flooded the {rng.choice(['kitchen', 'basement', 'office'])}.",
            policy=f"{cover} The deductible is {rng.choice([500, 1000])} dollars. {'Notices go to the address on file. ' * 20}",
            repair=f"Drying: {parts[0]} dollars. Floor: {parts[1]} dollars. Paint: {parts[2]} dollars. Total: {total} dollars.")})
    return made


def one(docs: Documents, client: Any) -> str:
    try:
        d = fill(Decision, "You handle an insurance claim alone. Decide cover, with the exact clause. Give the total estimate and its source. "
                 "Check that the documents agree, including the sums. List every problem. Write three kind sentences to the customer, "
                 f"with no promise.\n\n{docs.model_dump_json()}", client)
    except ValueError:
        return "needs_person"
    return "ready_for_adjuster" if d.coverage.covered == "yes" and not d.problems else "needs_person"


def team(docs: Documents, client: Any) -> str:
    return process("T", docs, client).status


results: dict[str, list[dict[str, Any]]] = {}
chosen = cases()[: int(sys.argv[1]) if len(sys.argv) > 1 else 60]
for design in (one, team):
    meter, began, rows = Meter(), time.perf_counter(), []
    for case in chosen:
        status = design(case["docs"], meter)
        rows.append({"id": case["id"], "kind": case["kind"], "ok": status == case["right"], "status": status})
    results[design.__name__] = rows
    low, high = interval([float(r["ok"]) for r in rows])
    kinds = {k: f"{sum(r['ok'] for r in rows if r['kind'] == k)}/{sum(r['kind'] == k for r in rows)}" for k in ("easy", "unclear", "conflict")}
    print(f"{design.__name__:5} {sum(r['ok'] for r in rows)}/{len(rows)} ({low:.0%} to {high:.0%})  tokens {meter.tokens // len(rows)}"
          f"  seconds {(time.perf_counter() - began) / len(rows):.1f}  {kinds}")
mean, low, high = compare(results["one"], results["team"])
print(f"team minus one: {mean:+.0%} ({low:+.0%} to {high:+.0%})")
Path("data/one_vs_team.json").write_text(json.dumps(results, indent=1))
