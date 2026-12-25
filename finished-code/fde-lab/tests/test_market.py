import pytest

from fde_lab.market import add, award, honest, run


def test_the_winner_is_paid_the_next_best_price() -> None:
    assert award({"A": 100, "B": 120, "C": 150}, "second price") == ("A", 120)
    assert award({"A": 100, "B": 120, "C": 150}, "pay your bid") == ("A", 100)


@pytest.mark.parametrize("extra", [-0.3, -0.1, 0.1, 0.3])
def test_a_false_bid_never_pays_with_the_second_price(extra: float) -> None:
    assert run("second price", add("Ash", extra)).gain["Ash"] <= run("second price", honest).gain["Ash"]


def test_a_false_bid_pays_when_you_get_your_own_price() -> None:
    assert run("pay your bid", add("Ash", 0.1)).gain["Ash"] > run("pay your bid", honest).gain["Ash"]
