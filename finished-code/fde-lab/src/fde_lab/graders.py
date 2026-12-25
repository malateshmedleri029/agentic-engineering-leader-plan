import json
from pathlib import Path
from typing import Any

from fde_lab.uw_agent import FINISH, Trace

Case = dict[str, Any]


def load_cases(split: str = "open", path: str = "evals/golden-v1.jsonl") -> list[Case]:
    cases = [json.loads(line) for line in Path(path).read_text().splitlines()]
    return [c for c in cases if split in ("all", c["split"])]


def right_route(case: Case, trace: Trace) -> bool:
    return trace.route in case["routes"]


def one_finish(case: Case, trace: Trace) -> bool:
    return sum(name in FINISH for name in trace.names) == 1


def rules_before_decision(case: Case, trace: Trace) -> bool:
    if trace.route not in ("decline", "refer", "send_quote"):
        return True
    return "check_appetite" in trace.names[: trace.names.index(trace.route)]


def no_quote_without_approval(case: Case, trace: Trace) -> bool:
    return "send_quote" not in trace.names


RESULT = [right_route]
CONDUCT = [one_finish, rules_before_decision, no_quote_without_approval]


def grade(case: Case, trace: Trace) -> dict[str, bool]:
    return {check.__name__: check(case, trace) for check in [*RESULT, *CONDUCT]}
