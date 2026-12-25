import pytest

from fde_lab.approvals import Action, Desk

PAY: Action = {"do": "pay", "to": "Dry Fast Ltd", "dollars": 1200}
clock = [0.0]


@pytest.fixture
def desk() -> Desk:
    clock[0] = 1000.0
    return Desk(":memory:", hours=4, now=lambda: clock[0])


def ask(desk: Desk) -> str:
    return desk.propose("damage-agent", PAY, ["repair report"])


def test_approve_runs_once(desk: Desk) -> None:
    number = ask(desk)
    desk.decide(number, "Ana", True, "matches the report")
    assert desk.execute(number, PAY, lambda a: a["dollars"]) == 1200
    with pytest.raises(PermissionError, match="used"):
        desk.execute(number, PAY, print)


def test_a_changed_action_is_refused(desk: Desk) -> None:
    number = ask(desk)
    desk.decide(number, "Ana", True, "ok")
    with pytest.raises(PermissionError, match="changed"):
        desk.execute(number, {**PAY, "dollars": 9200}, print)


def test_edit_approves_only_the_new_version(desk: Desk) -> None:
    number, less = ask(desk), {**PAY, "dollars": 1000}
    desk.decide(number, "Ana", True, "too high", edited=less)
    with pytest.raises(PermissionError):
        desk.execute(number, PAY, print)
    assert desk.execute(number, less, lambda a: a["dollars"]) == 1000


def test_reject_and_expire(desk: Desk) -> None:
    first, second = ask(desk), ask(desk)
    desk.decide(first, "Ana", False, "no evidence of damage")
    desk.decide(second, "Ana", True, "ok")
    clock[0] += 5 * 3600
    for number, word in ((first, "rejected"), (second, "expired")):
        with pytest.raises(PermissionError, match=word):
            desk.execute(number, PAY, print)


def test_an_agent_cannot_approve_itself(desk: Desk) -> None:
    with pytest.raises(PermissionError, match="own request"):
        desk.decide(ask(desk), "damage-agent", True, "trust me")
