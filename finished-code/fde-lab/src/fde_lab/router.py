import re
from dataclasses import dataclass, field
from typing import Any

from pydantic import ValidationError

from fde_lab.intake import TOOL, Submission
from fde_lab.llm import LITE, PRO, ask, user

PRICE = {LITE: (0.30, 2.50), PRO: (0.80, 3.20)}  # dollars for a million tokens, in and out. Look up today's prices.
CACHED = 0.25  # what a cached token costs, as a share of the normal price. Check this for your model too.


@dataclass
class Bill:
    dollars: float = 0
    calls: int = 0
    cached: int = 0
    big: int = 0
    notes: list[str] = field(default_factory=list)


class Meter:
    """Sits between our code and Bedrock, and adds up the bill."""
    def __init__(self, client: Any, cache: bool = False) -> None:
        self.client, self.cache, self.bill = client, cache, Bill()

    def converse(self, **request: Any) -> Any:
        if self.cache and request.get("system"):
            request["system"] = [*request["system"], {"cachePoint": {"type": "default"}}]  # everything above this line is kept for 5 minutes
        reply = self.client.converse(**request)
        used, (price_in, price_out) = reply["usage"], PRICE[request["modelId"]]
        read, wrote = used.get("cacheReadInputTokens", 0), used.get("cacheWriteInputTokens", 0)
        self.bill.dollars += ((used["inputTokens"] + wrote) * price_in + read * price_in * CACHED + used["outputTokens"] * price_out) / 1e6
        self.bill.calls += 1
        self.bill.cached += read
        self.bill.big += request["modelId"] == PRO
        return reply


def read(email: str, model: str, handbook: str, client: Any) -> Submission:
    reply = ask([user(email)], model=model, system=handbook, tools=TOOL, client=client)
    try:
        return Submission.model_validate(reply.calls[0]["input"]) if reply.calls else Submission()
    except ValidationError:
        return Submission()


def doubts(email: str, s: Submission) -> list[str]:
    """Free checks that tell us when the small model probably failed."""
    plain, found = email.replace(",", ""), []
    for name in ("square_feet", "insured_value"):
        value = getattr(s, name)
        if value and f"{value:.0f}" not in plain and not re.search(r"\d\s?(k|m|million|thousand|sqm)\b", plain, re.IGNORECASE):
            found.append(f"{name} is not in the email")
    if s.insured and s.insured.lower() not in email.lower():
        found.append("the insured is not in the email")
    if s.square_feet is None and re.search(r"sq|feet|sf\b", plain, re.IGNORECASE):
        found.append("the email mentions a size, and we have none")
    return found


def route(email: str, handbook: str, client: Any) -> tuple[Submission, str]:
    """The small model first. The large one only when a check fails."""
    s = read(email, LITE, handbook, client)
    why = doubts(email, s)
    return (read(email, PRO, handbook, client), "; ".join(why)) if why else (s, "")
