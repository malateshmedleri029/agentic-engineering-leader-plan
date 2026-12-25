from pathlib import Path

import pytest

from fde_lab import rules
from fde_lab.rules import Example, Rule


@pytest.fixture(autouse=True)
def filled(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    Path("evals").mkdir()
    rules.save([Rule(id="R1", words="Steel is cheaper than brick.", examples=[Example(change={"CON": "S"}, expect={"RC": "A", "PRM": 3200})], passed=1)])


def test_a_rejection_needs_a_reason_and_becomes_a_test() -> None:
    with pytest.raises(ValueError, match="reason"):
        rules.decide("R1", "rejected", "Kim", "")
    rules.decide("R1", "rejected", "Kim", "Only below 5 million.")
    assert "Only below 5 million" in Path("evals/rule-corrections.jsonl").read_text()
    assert rules.progress() == {"proven": 0, "waiting": 0, "disputed": 1}


def test_accepted_is_not_enough_without_passing_examples() -> None:
    rules.decide("R1", "accepted", "Kim", "")
    assert rules.progress()["proven"] == 1
    listed = rules.load()
    listed[0].passed = 0
    rules.save(listed)
    assert rules.progress()["proven"] == 0


def test_nobody_decides_without_a_name() -> None:
    with pytest.raises(ValueError):
        rules.decide("R1", "accepted", " ", "")
