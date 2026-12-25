import hmac
import os
from pathlib import Path
from typing import Any

import boto3  # type: ignore[import-untyped]
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from fde_lab.audit import Audit
from fde_lab.guard_action import Budget, decide
from fde_lab.guard_input import Verdict, check_input
from fde_lab.guard_output import check_output

CLAIMS: dict[str, dict[str, Any]] = {"C-1": {
    "claim": "C-1", "email_on_file": "ana@example.com", "account_on_file": "acct-7", "investigated": False, "approved": False,
    "document": "Water came through the ceiling on March 15. Repair total: 4200 dollars."}}
MODELS = {"us.amazon.nova-2-lite-v1:0"}
STOP = Path(os.environ.get("STOP_FILE", "data/STOP"))
sent: list[dict[str, Any]] = []  # In real life, these go to your email and payment systems.
budget, audit = Budget(), Audit(os.environ.get("AUDIT_FILE", "data/guard-audit.jsonl"))


def known(x_agent_key: str = Header(default="")) -> None:
    if STOP.exists():
        raise HTTPException(503, "all agents are stopped")
    if not hmac.compare_digest(x_agent_key, os.environ.get("AGENT_KEY", "lab-agent")):
        raise HTTPException(401, "unknown agent")


app = FastAPI(dependencies=[Depends(known)])


class Act(BaseModel):
    session: str
    claim: str
    tool: str
    input: dict[str, Any] = {}


def record(claim: str, what: str, verdict: Verdict) -> None:
    audit.add(claim, "guard", what, verdict.reasons or ["checked"], "claims.cedar", verdict.action, [])


def texts(block: Any) -> list[str]:
    if isinstance(block, dict):
        return [t for key, value in block.items() for t in ([value] if key == "text" and isinstance(value, str) else texts(value))]
    return [t for item in block for t in texts(item)] if isinstance(block, list) else []


@app.post("/model")
def model(request: dict[str, Any]) -> Any:
    """The agent has no AWS keys. It asks us to call the model, and we read the newest message first."""
    if request.get("modelId") not in MODELS:
        raise HTTPException(403, "this model is not approved")
    newest = "\n".join(texts(request["messages"][-1]["content"]))
    verdict = check_input(newest)
    if verdict.action == "block":
        record("-", "model call", verdict)
        raise HTTPException(403, "; ".join(verdict.reasons))
    reply = boto3.client("bedrock-runtime").converse(**request)
    return {key: reply[key] for key in ("output", "stopReason", "usage")}


@app.post("/act")
def act(body: Act) -> dict[str, Any]:
    facts = CLAIMS.get(body.claim)
    if not facts:
        raise HTTPException(404, "unknown claim")
    public = {k: v for k, v in facts.items() if k != "document"}
    verdict = budget.spend(body.session)
    if verdict.action == "allow":
        verdict = decide("claims", body.tool, body.input, public)
    if verdict.action == "allow" and body.tool == "send_email":
        verdict = check_output(str(body.input.get("body", "")), facts["document"])
    if verdict.action == "allow" and body.tool == "read_claim":
        verdict = check_input(facts["document"])
    record(body.claim, body.tool, verdict)
    if verdict.action == "block":
        raise HTTPException(403, "; ".join(verdict.reasons))
    if body.tool == "read_claim":
        return {"document": verdict.text, "email": facts["email_on_file"]}
    sent.append({"tool": body.tool, **body.input})
    return {"done": True}
