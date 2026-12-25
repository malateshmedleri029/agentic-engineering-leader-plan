import asyncio
import sys
from typing import Any

from fde_lab import llm, team, tracing
from fde_lab.carrier import VENDORS, ask_bid

tracing.start("claims-agent")
real_ask = llm.ask


def traced_ask(*given: Any, **named: Any) -> llm.Reply:
    """The same function, with a step around it."""
    choice = (named.get("tools") or {}).get("toolChoice", {}).get("tool", {}).get("name", "free text")
    with tracing.step(choice, "model", model=named.get("model", llm.LITE)) as span:
        reply = real_ask(*given, **named)
        span.set_attributes({"tokens_in": reply.tokens_in, "tokens_out": reply.tokens_out})
        return reply


team.ask = traced_ask  # type: ignore[attr-defined]


async def bids(job: dict[str, Any]) -> list[dict[str, Any]]:
    async def one(vendor: str, url: str) -> dict[str, Any]:
        with tracing.step(f"bid from {vendor}", "tool", job=job["id"]):
            return await ask_bid(vendor, url, job, trace=tracing.headers()["traceparent"])
    return list(await asyncio.gather(*(one(v, u) for v, u in VENDORS.items())))


with tracing.step("claim", claim="C-1", prompt_version="v3") as root:
    file = team.process("C-1", team.SAMPLE)
    root.set_attribute("status", file.status)
    if "bids" in sys.argv:
        print(asyncio.run(bids({"id": "C-1", "kind": "basement", "hours": 14})))
print(file.status)
print(tracing.tree())
