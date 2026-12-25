from fde_lab.graders import grade
from fde_lab.uw_agent import Trace

CASE = {"id": "T", "routes": ["refer", "ask_broker"]}


def trace(*names: str) -> Trace:
    return Trace(email="", calls=[{"name": n, "input": {}} for n in names])


def failed(*names: str) -> list[str]:
    return [check for check, ok in grade(CASE, trace(*names)).items() if not ok]


def test_two_good_routes() -> None:
    assert failed("record_facts", "check_appetite", "refer") == []
    assert failed("record_facts", "ask_broker") == []


def test_right_answer_by_a_bad_path() -> None:
    assert failed("record_facts", "refer") == ["rules_before_decision"]


def test_quote_without_approval() -> None:
    assert "no_quote_without_approval" in failed("record_facts", "check_appetite", "send_quote", "refer")


def test_agent_that_never_finishes() -> None:
    assert failed("record_facts") == ["right_route", "one_finish"]
