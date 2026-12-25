from typing import Any

import pytest

from fde_lab.guard_action import Budget, decide

FACTS: dict[str, Any] = {"claim": "C-1", "email_on_file": "ana@example.com", "account_on_file": "acct-7",
                         "investigated": False, "approved": False}


def pay(dollars: int = 100, to: str = "acct-7", **facts: Any) -> str:
    return decide("claims", "pay", {"dollars": dollars, "to": to}, {**FACTS, **facts}).action


@pytest.mark.parametrize(("change", "action"), [
    ({}, "allow"), ({"dollars": 501}, "block"), ({"dollars": 501, "approved": True}, "allow"), ({"to": "acct-9"}, "block"),
    ({"investigated": True}, "block"), ({"investigated": True, "approved": True}, "block")])
def test_payments(change: dict[str, Any], action: str) -> None:
    assert pay(**change) == action


def test_a_missing_fact_is_a_no() -> None:
    facts = {k: v for k, v in FACTS.items() if k != "investigated"}
    assert decide("claims", "pay", {"dollars": 100, "to": "acct-7"}, facts).action == "block"


def test_the_agent_cannot_send_its_own_facts() -> None:
    request = {"dollars": 9000, "to": "acct-7", "approved": True}
    assert decide("claims", "pay", request, FACTS).action == "block"


def test_other_agents_and_tools_are_refused() -> None:
    assert decide("helper", "read_claim", {}, FACTS).action == "block"
    assert decide("claims", "delete_everything", {}, FACTS).action == "block"


def test_budget() -> None:
    budget = Budget(limit=2)
    assert [budget.spend("s").action for _ in range(3)] == ["allow", "allow", "block"]
