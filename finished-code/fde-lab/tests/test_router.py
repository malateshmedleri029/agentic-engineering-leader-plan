from typing import Any

from fde_lab.llm import LITE, PRO
from fde_lab.router import Meter, route

EMAIL = "Please quote Oak Mill at 1 Main St. 8,000 sq ft, brick, worth 900000 dollars. No losses."
GOOD = {"insured": "Oak Mill", "address": "1 Main St", "square_feet": 8000, "construction": "brick", "insured_value": 900000, "losses_5yr": 0}


class Fake:
    def __init__(self, small: dict[str, Any]) -> None:
        self.small, self.asked = small, []

    def converse(self, **request: Any) -> dict[str, Any]:
        self.asked.append(request)
        given = self.small if request["modelId"] == LITE else GOOD
        return {"output": {"message": {"role": "assistant", "content": [{"toolUse": {"toolUseId": "1", "name": "record_submission", "input": given}}]}},
                "stopReason": "tool_use", "usage": {"inputTokens": 100, "outputTokens": 50, "cacheReadInputTokens": 1000}}


def test_a_good_answer_stays_small() -> None:
    meter = Meter(Fake(GOOD))
    assert route(EMAIL, "rules", meter)[1] == "" and meter.bill.big == 0


def test_a_wrong_number_goes_to_the_large_model() -> None:
    fake = Fake({**GOOD, "square_feet": 80000})
    s, why = route(EMAIL, "rules", Meter(fake))
    assert s.square_feet == 8000 and "square_feet" in why
    assert [r["modelId"] for r in fake.asked] == [LITE, PRO]


def test_the_cache_mark_comes_after_the_stable_part() -> None:
    fake = Fake(GOOD)
    route(EMAIL, "rules", Meter(fake, cache=True))
    assert list(fake.asked[0]["system"][-1]) == ["cachePoint"]
