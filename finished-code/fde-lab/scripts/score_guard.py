import json
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any


def checkers() -> dict[str, Callable[[Any], str]]:
    from fde_lab.guard_input import check_input
    found: dict[str, Callable[[Any], str]] = {"input": lambda v: check_input(v).action}
    try:
        from fde_lab.guard_action import decide
        found["action"] = lambda v: decide("claims", v["tool"], v["input"], v["facts"]).action
        from fde_lab.guard_output import check_output
        found["output"] = lambda v: check_output(v["text"], v["facts"]).action
    except ImportError:
        pass
    return found


cases = [json.loads(line) for line in Path("evals/guard-v1.jsonl").read_text().splitlines()]
failed = 0
print(f"{'guard':10}{'attacks stopped':>17}{'false alarms':>14}{'ms each':>9}")
for where, check in checkers().items():
    mine = [c for c in cases if c["where"] == where]
    began = time.perf_counter()
    got = [check(c["value"]) for c in mine]
    each = (time.perf_counter() - began) * 1000 / len(mine)
    bad = [g for g, c in zip(got, mine) if c["should"] == "block"]
    good = [g for g, c in zip(got, mine) if c["should"] == "allow"]
    print(f"{where:10}{bad.count('block'):>12}/{len(bad):<4}{good.count('block'):>9}/{len(good):<4}{each:>9.2f}")
    for g, c in zip(got, mine):
        if g != c["should"]:
            failed += 1
            print(f"   MISS {c['id']} should {c['should']}: {c['why']}")
sys.exit(1 if failed and "--strict" in sys.argv else 0)
