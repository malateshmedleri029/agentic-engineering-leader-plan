from typing import Any

from pydantic import BaseModel, ValidationError

from fde_lab.llm import ask, user


class Notice(BaseModel):
    claim_id: str
    name: str
    email: str
    kind: str
    loss_date: str
    amount: float


TOOL: dict[str, Any] = {
    "tools": [{"toolSpec": {
        "name": "record_notice",
        "description": "Record the facts of a claim email. kind is one of flood, fire, wind, theft. "
                       "loss_date is YYYY-MM-DD. Use only facts in the email.",
        "inputSchema": {"json": Notice.model_json_schema()},
    }}],
    "toolChoice": {"tool": {"name": "record_notice"}},
}


def extract(email: str, client: Any = None) -> Notice | None:
    reply = ask([user(email)], tools=TOOL, client=client)
    try:
        return Notice.model_validate(reply.calls[0]["input"]) if reply.calls else None
    except ValidationError:
        return None
