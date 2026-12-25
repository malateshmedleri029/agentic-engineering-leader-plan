import asyncio
import json
from collections.abc import AsyncIterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from fde_lab import rules
from fde_lab.llm import ask, user

app = FastAPI(title="Rules")


class Decision(BaseModel):
    state: str
    reviewer: str
    reason: str = ""
    words: str = ""


@app.get("/rules")
def listed() -> dict[str, object]:
    return {"rules": [r.model_dump() for r in rules.load()], "progress": rules.progress()}


@app.post("/rules/{rule_id}")
def decide(rule_id: str, d: Decision) -> dict[str, object]:
    try:
        return rules.decide(rule_id, d.state, d.reviewer, d.reason, d.words).model_dump()
    except (ValueError, StopIteration) as exc:
        raise HTTPException(422, str(exc) or "no such rule") from exc


@app.get("/explain")
async def explain(request: Request) -> StreamingResponse:
    """Explain each rule in plain words. Between two model calls, it checks if anyone still listens."""
    async def events() -> AsyncIterator[str]:
        def line(**event: object) -> str:
            return json.dumps(event) + "\n"
        todo = rules.load()
        try:
            for number, rule in enumerate(todo, 1):
                if await request.is_disconnected():
                    break
                yield line(type="step", text=f"Reading rule {number} of {len(todo)}: {rule.words}")
                print("model call for", rule.id, flush=True)
                reply = await asyncio.to_thread(ask, [user(f"Explain this insurance pricing rule to a new underwriter in one short sentence: {rule.words}")])
                yield line(type="evidence", rule=rule.id, text=reply.text, passed=rule.passed, of=len(rule.examples))
            yield line(type="done")
        except asyncio.CancelledError:
            print("STOPPED by the reader", flush=True)
            raise
        except Exception as exc:  # noqa: BLE001 - the screen should say what went wrong
            yield line(type="error", text=f"{type(exc).__name__}: {exc}"[:200])
    return StreamingResponse(events(), media_type="application/x-ndjson", headers={"Cache-Control": "no-store"})
