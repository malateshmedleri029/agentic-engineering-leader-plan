from typing import Any, Literal

from pydantic import BaseModel, ValidationError

from fde_lab.llm import ask, user
from fde_lab.underwriting import GUIDELINES, find_missing

Route = Literal["ask_broker", "decline", "refer"]


class Submission(BaseModel):
    insured: str | None = None
    address: str | None = None
    square_feet: int | None = None
    construction: str | None = None
    insured_value: float | None = None
    losses_5yr: int | None = None
    sprinklers: bool | None = None
    miles_to_river: float | None = None


class Outcome(BaseModel):
    route: Route
    reasons: list[str]
    submission: Submission


TOOL: dict[str, Any] = {
    "tools": [{"toolSpec": {
        "name": "record_submission",
        "description": "Record the facts of a broker's email. Leave out any fact that the email does not state.",
        "inputSchema": {"json": Submission.model_json_schema()},
    }}],
    "toolChoice": {"tool": {"name": "record_submission"}},
}


def read_email(email: str, client: Any = None) -> Submission:
    reply = ask([user(email)], tools=TOOL, client=client)
    try:
        return Submission.model_validate(reply.calls[0]["input"]) if reply.calls else Submission()
    except ValidationError:
        return Submission()


def check_appetite(s: Submission) -> tuple[Route, list[str]]:
    if (s.square_feet or 0) > 20_000 and s.sprinklers is False:
        return "decline", [GUIDELINES["sprinklers"]]
    reasons = []
    if "wood" in (s.construction or "").lower() and (s.insured_value or 0) > 2_000_000:
        reasons.append(GUIDELINES["wood"])
    if s.miles_to_river is not None and s.miles_to_river < 1:
        reasons.append(GUIDELINES["flood"])
    if (s.losses_5yr or 0) > 2:
        reasons.append(GUIDELINES["losses"])
    return "refer", reasons or ["Within appetite. An underwriter decides."]


def decide(s: Submission) -> Outcome:
    missing = find_missing(s.model_dump())
    if missing:
        return Outcome(route="ask_broker", reasons=[f"Missing: {name}" for name in missing], submission=s)
    route, reasons = check_appetite(s)
    return Outcome(route=route, reasons=reasons, submission=s)


def handle(email: str, client: Any = None) -> Outcome:
    return decide(read_email(email, client))
