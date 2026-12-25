import datetime as dt
from pathlib import Path
from typing import Any

import pytest

from fde_lab.release import HIGH, Live, next_step, problems, risk

TODAY = dt.date(2027, 3, 1)


@pytest.fixture
def card(tmp_path: Path) -> dict[str, Any]:
    (tmp_path / "proof.md").write_text("done")
    return {"name": "Claims desk", "owner": "Head of claims", "builder": "Mal", "approver": "Risk officer",
            "questions": {"talks_to_customers": True, "changes_cover_price_or_payment": True, "uses_personal_data": True, "acts_without_a_person": False},
            "proof": {n: {"file": "proof.md", "date": TODAY - dt.timedelta(days=5), "by": "Dana"} for n in HIGH}}


def test_full_proof_is_ready(card: dict[str, Any], tmp_path: Path) -> None:
    assert risk(card) == "high"
    assert problems(card, tmp_path, TODAY) == []


@pytest.mark.parametrize("name", HIGH)
def test_each_missing_proof_blocks(card: dict[str, Any], tmp_path: Path, name: str) -> None:
    del card["proof"][name]
    assert problems(card, tmp_path, TODAY) == [f"{name}: no proof yet"]


def test_old_empty_or_unsigned_proof_blocks(card: dict[str, Any], tmp_path: Path) -> None:
    (tmp_path / "empty.md").write_text(" ")
    card["proof"]["stop"]["date"] = TODAY - dt.timedelta(days=91)
    card["proof"]["privacy"]["file"] = "empty.md"
    card["proof"]["runbook"]["by"] = ""
    assert len(problems(card, tmp_path, TODAY)) == 3


def test_nobody_approves_their_own_work(card: dict[str, Any], tmp_path: Path) -> None:
    card["approver"] = "Mal"
    assert problems(card, tmp_path, TODAY) == ["the approver also built or owns it"]


def test_the_rollout() -> None:
    good = Live(300, 5, 0, 4.0)
    assert next_step("shadow", good, 0.05, 6) == "go to 5%"
    assert next_step("5%", Live(50, 0, 0, 1.0), 0.05, 6) == "wait"
    assert next_step("25%", Live(5, 0, 1, 1.0), 0.05, 6) == "roll back"
    assert next_step("25%", Live(300, 5, 0, 9.0), 0.05, 6) == "roll back"
    assert next_step("100%", good, 0.05, 6).startswith("stay")
