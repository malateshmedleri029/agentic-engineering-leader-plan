from pathlib import Path

import pytest

from fde_lab import register


@pytest.fixture(autouse=True)
def filled(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(register, "FILE", tmp_path / "agents.json")
    register.sample()


def test_the_switch_works_at_once() -> None:
    register.may_run("payer")
    register.switch("payer", False)
    with pytest.raises(PermissionError, match="stopped"):
        register.may_run("payer")


def test_an_unknown_agent_cannot_start() -> None:
    with pytest.raises(PermissionError, match="not in the register"):
        register.may_run("shadow-agent")


def test_gaps_and_risk() -> None:
    agents = register.load()
    assert agents["payer"].tier == "high" and "acts without a policy" in agents["payer"].gaps
    assert agents["intake"].gaps == ["no owner", "never tested"]
