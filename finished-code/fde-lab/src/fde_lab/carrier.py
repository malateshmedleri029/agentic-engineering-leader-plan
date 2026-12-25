import asyncio
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Any

import httpx
import jwt
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_data_parts, get_message_text, new_data_message
from a2a.types import Role, SendMessageRequest, TaskState

ME = os.environ.get("COMPANY", "carrier")
VENDORS = {"Ash": "http://localhost:9101", "Birch": "http://localhost:9102", "Cedar": "http://localhost:9103"}


def token(vendor: str, company: str = ME, minutes: int = 5) -> str:
    """Signed with our private key, for this one vendor, for a few minutes."""
    return jwt.encode({"iss": company, "aud": vendor, "exp": int(time.time()) + minutes * 60, "jti": uuid.uuid4().hex},
                      Path(f"keys/{company}/private.pem").read_text(), algorithm="RS256")


async def ask_bid(vendor: str, url: str, job: dict[str, Any], http: httpx.AsyncClient | None = None, company: str = ME,
                  trace: str = "") -> dict[str, Any]:
    """Send one task to another company's agent, and follow it until it ends."""
    own = http or httpx.AsyncClient(timeout=20)
    own.headers["Authorization"] = f"Bearer {token(vendor, company)}"
    own.headers["traceparent"] = trace or f"00-{uuid.uuid4().hex}-{uuid.uuid4().hex[:16]}-01"
    out: dict[str, Any] = {"vendor": vendor, "job": job["id"], "states": []}
    try:
        card = await A2ACardResolver(own, url).get_agent_card()
        client = await create_client(card, ClientConfig(httpx_client=own))
        async for event in client.send_message(SendMessageRequest(message=new_data_message(job, role=Role.ROLE_USER))):
            if event.HasField("artifact_update"):
                out |= get_data_parts(event.artifact_update.artifact.parts)[0]
            elif event.HasField("status_update"):
                status = event.status_update.status
                out["states"].append(TaskState.Name(status.state).removeprefix("TASK_STATE_").lower())
                if status.HasField("message"):
                    out["said"] = get_message_text(status.message)
    except Exception as exc:  # noqa: BLE001 - a partner's failure is an answer too
        out["error"] = f"{type(exc).__name__}: {exc}"[:200]
    finally:
        if http is None:
            await own.aclose()
    return out


async def all_bids(job: dict[str, Any], company: str = ME) -> list[dict[str, Any]]:
    return list(await asyncio.gather(*(ask_bid(v, url, job, company=company) for v, url in VENDORS.items())))


if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else "kitchen"
    hours = sys.argv[2] if len(sys.argv) > 2 else "12"
    asked: dict[str, Any] = {"id": "J-1", "kind": kind} | ({"hours": float(hours)} if hours != "unknown" else {})
    for answer in asyncio.run(all_bids(asked)):
        print(answer)
