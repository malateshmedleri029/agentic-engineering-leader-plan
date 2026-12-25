import pytest

from fde_lab.intake import Submission, decide

GOOD = Submission(insured="Oak Mill", address="1 Main St", square_feet=8000, construction="brick",
                  insured_value=900_000, losses_5yr=0, sprinklers=True, miles_to_river=5)


@pytest.mark.parametrize(("change", "route", "reason"), [
    ({}, "refer", "Within appetite"),
    ({"address": None}, "ask_broker", "address"),
    ({"square_feet": 30_000, "sprinklers": False}, "decline", "G-12"),
    ({"construction": "Wood frame", "insured_value": 3_000_000}, "refer", "G-15"),
    ({"miles_to_river": 0.5}, "refer", "G-21"),
    ({"losses_5yr": 3}, "refer", "G-30"),
    ({"losses_5yr": 0}, "refer", "Within appetite"),
])
def test_routes(change: dict[str, object], route: str, reason: str) -> None:
    outcome = decide(GOOD.model_copy(update=change))
    assert outcome.route == route
    assert reason in outcome.reasons[0]
