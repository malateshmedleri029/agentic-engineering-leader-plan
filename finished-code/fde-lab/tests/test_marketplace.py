from pathlib import Path

from fde_lab.durable import Outside
from fde_lab.marketplace import Market, here, twenty_jobs
from fde_lab.saga import Bank


def yes(dollars: int) -> bool:
    return True


def test_planted_failures_leave_no_debt(tmp_path: Path) -> None:
    market = Market(tmp_path)
    states = [market.place(job, here, yes, fail) for job, fail in twenty_jobs()]
    assert sum(s == "finished" for s in states) == 17
    for (job, _), state in zip(twenty_jobs(), states):
        if state != "finished":
            assert not any(Bank(Outside(str(tmp_path / f"{job['id']}.db"))).balances().values())


def test_a_repairer_never_sees_a_rival(tmp_path: Path) -> None:
    market = Market(tmp_path)
    for job, fail in twenty_jobs():
        market.place(job, here, yes, fail)
    text = str(market.seen_by("Birch"))
    assert "Ash" not in text and "Cedar" not in text
    lost = [row for row in market.seen_by("Birch") if row["result"] == "not chosen"]
    assert lost and all(row["price"] is None and row["state"] is None for row in lost)


def test_running_it_again_changes_nothing(tmp_path: Path) -> None:
    job, _ = twenty_jobs()[0]
    first = Market(tmp_path).place(job, here, yes)
    assert Market(tmp_path).place(job, lambda j: [], yes) == first
