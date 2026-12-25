from collections import Counter
from pathlib import Path
from typing import Any

import cedarpy

from fde_lab.guard_input import Verdict

RULES = Path("policies/claims.cedar")
BUDGET = 20


def decide(agent: str, tool: str, given: dict[str, Any], facts: dict[str, Any]) -> Verdict:
    """given comes from the agent, so it is only a request. facts come from us, and always win."""
    context = {key: value for key, value in {**given, **facts}.items() if isinstance(value, bool | int | str)}
    try:
        answer = cedarpy.is_authorized(
            {"principal": f'Agent::"{agent}"', "action": f'Action::"{tool}"', "resource": f'Claim::"{facts.get("claim", "")}"',
             "context": context}, RULES.read_text(), [])
    except Exception as exc:  # noqa: BLE001 - a rule that can't be checked is a no
        return Verdict(action="block", reasons=[f"the rules could not be checked: {type(exc).__name__}"])
    if answer.allowed:
        return Verdict(action="allow", reasons=list(answer.diagnostics.reasons))
    return Verdict(action="block", reasons=[f"no rule permits {tool} with these facts", *answer.diagnostics.reasons])


class Budget:
    """Stops an agent that runs for ever."""
    def __init__(self, limit: int = BUDGET) -> None:
        self.limit, self.used = limit, Counter[str]()

    def spend(self, session: str) -> Verdict:
        self.used[session] += 1
        if self.used[session] > self.limit:
            return Verdict(action="block", reasons=[f"more than {self.limit} actions in one session"])
        return Verdict(action="allow")
