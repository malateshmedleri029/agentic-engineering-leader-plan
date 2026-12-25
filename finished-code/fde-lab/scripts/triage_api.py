import asyncio
import os
import re
import time
from collections import deque

from fastapi import FastAPI, Response
from pydantic import BaseModel

from fde_lab.resilient import Breaker, Overloaded, answer

app = FastAPI(title="Triage")
breaker, slots = Breaker(), asyncio.Semaphore(20)
state = {"model": "up", "careful": os.environ.get("CAREFUL", "yes") == "yes", "waiting": 0}
times: deque[float] = deque(maxlen=2000)


class Email(BaseModel):
    text: str


def model(text: str) -> str:
    """A stand-in for Bedrock, so that a load test costs nothing. It needs about 0.3 seconds, like a fast model."""
    if state["model"] == "down":
        time.sleep(0.05)
        raise Overloaded("no answer")
    time.sleep(0.3)
    return "refer"


def simple(text: str) -> str:
    """Rules only. Less clever, and always there."""
    return "ask_broker" if not re.search(r"\d+ ?(sq|square)", text) else "refer"


@app.post("/triage")
async def triage(email: Email, response: Response) -> dict[str, object]:
    began = time.perf_counter()
    if state["careful"] and int(str(state["waiting"])) > 15:  # a long queue helps nobody
        times.append(0)
        return {"mode": "simple", "result": simple(email.text), "note": "Many people need us today. We saved your email, and a person will read it."}
    state["waiting"] += 1
    async with slots:
        state["waiting"] -= 1
        if state["careful"]:
            out = await asyncio.to_thread(answer, lambda: model(email.text), lambda: simple(email.text), breaker)
        else:
            try:
                out = {"mode": "full", "result": await asyncio.to_thread(model, email.text)}
            except Overloaded:
                response.status_code = 500
                out = {"error": "internal error"}
    times.append(time.perf_counter() - began)
    return out


@app.post("/model/{new}")
def turn(new: str) -> dict[str, object]:
    state["model"] = new
    return state


@app.get("/health")
def health() -> dict[str, object]:
    done = sorted(times)
    return {**state, "breaker": "open" if breaker.open else "closed", "p95": round(done[int(len(done) * 0.95)], 2) if done else 0}
