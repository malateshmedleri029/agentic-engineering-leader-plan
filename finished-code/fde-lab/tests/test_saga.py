from pathlib import Path

import pytest

from fde_lab.durable import STEPS, Journal, Outside, repair
from fde_lab.saga import Bank, repair_job, run_saga


def test_a_second_run_changes_nothing(tmp_path: Path) -> None:
    journal, world = Journal(str(tmp_path / "j.db")), Outside(str(tmp_path / "w.db"))
    assert repair("C-1", journal, world) == repair("C-1", journal, world) == STEPS


@pytest.mark.parametrize("fail", ["reserve", "parts", "deposit", "rest", "letter"])
def test_nobody_is_out_of_pocket(tmp_path: Path, fail: str) -> None:
    world = Outside(str(tmp_path / "w.db"))
    assert run_saga("J-1", repair_job(world, fail), Journal(str(tmp_path / "j.db"))).startswith("undone")
    assert all(amount == 0 for amount in Bank(world).balances().values())


def test_undo_runs_backwards(tmp_path: Path) -> None:
    world = Outside(str(tmp_path / "w.db"))
    run_saga("J-1", repair_job(world, "deposit"), Journal(str(tmp_path / "j.db")))
    assert world.all() == ["slot reserved", "parts ordered", "parts returned", "slot released"]
