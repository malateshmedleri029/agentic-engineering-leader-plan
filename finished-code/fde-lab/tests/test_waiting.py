from pathlib import Path
from typing import Any

import pytest

from fde_lab.approvals import Desk
from fde_lab.waiting import Waiting

ACTION = {"claim": "C-1", "pay": 4200}


class Setup:
    def __init__(self, folder: Path) -> None:
        self.clock, self.paid, self.facts = 0.0, 0, {"estimate": 4200}
        self.desk = Desk(str(folder / "d.db"), hours=24, now=lambda: self.clock)
        self.waiting = Waiting(self.desk, folder / "w.json")
        self.number = self.waiting.pause("Pay?", "agent", ACTION, self.facts, "nothing is paid")

    def pay(self, action: dict[str, Any]) -> str:
        self.paid += action["pay"]
        return "paid"

    def check(self) -> list[str]:
        return self.waiting.check(lambda a: self.facts, self.pay)


@pytest.fixture
def s(tmp_path: Path) -> Setup:
    return Setup(tmp_path)


def test_yes_pays_once(s: Setup) -> None:
    s.desk.decide(s.number, "lee", True, "ok")
    s.check()
    s.check()
    assert s.paid == 4200


def test_silence_is_safe(s: Setup) -> None:
    s.clock = 25 * 3600
    assert "nothing is paid" in s.check()[0] and s.paid == 0


def test_an_old_yes_is_worth_nothing(s: Setup) -> None:
    s.desk.decide(s.number, "lee", True, "ok")
    s.clock = 25 * 3600
    s.check()
    assert s.paid == 0


def test_new_facts_stop_the_payment(s: Setup) -> None:
    s.desk.decide(s.number, "lee", True, "ok")
    s.facts = {"estimate": 9000}
    assert "facts changed" in s.check()[0] and s.paid == 0
