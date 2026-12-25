import os
import time
from pathlib import Path
from typing import Any

import jwt
import uvicorn
from a2a.helpers import (
    get_data_parts,
    new_data_part,
    new_task_from_user_message,
    new_text_message,
)
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
    HTTPAuthSecurityScheme,
    Role,
    SecurityRequirement,
    SecurityScheme,
    StringList,
)
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from fde_lab import tracing

RATES = {"Ash": 95, "Birch": 110, "Cedar": 88}  # dollars for an hour. No other company ever sees these.
PARTNERS = Path(os.environ.get("PARTNER_KEYS", "keys/partners"))  # one public key for each company that we work with


def price(name: str, job: dict[str, Any]) -> int:
    return round(RATES[name] * float(job["hours"]) + 60 * (1 + len(name) % 3))


class Repairer(AgentExecutor):
    def __init__(self, name: str) -> None:
        self.name = name

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        assert context.message
        task = context.current_task or new_task_from_user_message(context.message)
        await event_queue.enqueue_event(task)
        work = TaskUpdater(event_queue, task.id, task.context_id)
        parts = get_data_parts(context.message.parts)
        job = parts[0] if parts and isinstance(parts[0], dict) else {}
        if not job.get("hours"):
            await work.requires_input(new_text_message("How many hours of work are in the report?", role=Role.ROLE_AGENT))
            return
        await work.start_work(new_text_message(f"{self.name} is reading job {job['id']}.", role=Role.ROLE_AGENT))
        if job.get("kind") == "roof" and self.name == "Cedar":
            await work.reject(new_text_message("We don't repair roofs.", role=Role.ROLE_AGENT))
            return
        await work.add_artifact([new_data_part({"vendor": self.name, "job": job["id"], "bid": price(self.name, job)})], name="bid")
        await work.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        await TaskUpdater(event_queue, context.task_id or "", context.context_id or "").cancel()


def card(name: str, url: str) -> AgentCard:
    return AgentCard(
        name=f"{name} Repairs", description="Prices repair jobs after a claim.", version="1.0.0",
        supported_interfaces=[AgentInterface(protocol_binding="JSONRPC", protocol_version="1.0", url=url)],
        capabilities=AgentCapabilities(streaming=True), default_input_modes=["application/json"], default_output_modes=["application/json"],
        security_schemes={"company": SecurityScheme(http_auth_security_scheme=HTTPAuthSecurityScheme(scheme="bearer", bearer_format="JWT"))},
        security_requirements=[SecurityRequirement(schemes={"company": StringList(list=[])})],
        skills=[AgentSkill(id="bid", name="Bid on a repair", description="Send id, kind and hours. You get one sealed bid.",
                           tags=["repair"], examples=['{"id": "J-1", "kind": "kitchen", "hours": 12}'])])


def company(header: str, me: str) -> str | None:
    """Which partner signed this call? None means that we don't know them."""
    try:
        token = header.removeprefix("Bearer ")
        name = str(jwt.decode(token, options={"verify_signature": False}).get("iss", ""))
        known = {file.stem: file for file in PARTNERS.glob("*.pem")}
        jwt.decode(token, known[name].read_text(), algorithms=["RS256"], audience=me, issuer=name, options={"require": ["exp", "iss", "aud"]})
        return name
    except (jwt.InvalidTokenError, KeyError, OSError):
        return None


def build(name: str, url: str) -> Starlette:
    about = card(name, url)
    handler = DefaultRequestHandler(agent_executor=Repairer(name), task_store=InMemoryTaskStore(), agent_card=about)

    async def door(request: Request, call_next: Any) -> Response:
        if request.url.path == "/.well-known/agent-card.json":
            return await call_next(request)  # type: ignore[no-any-return]
        who = company(request.headers.get("authorization", ""), name)
        print(f"{time.strftime('%H:%M:%S')} {name}: call from {who or 'UNKNOWN, refused'}  trace {request.headers.get('traceparent', '-')}", flush=True)
        if not who:
            return JSONResponse({"error": "We don't know your company. Ask us for a partner agreement."}, 401)
        with tracing.from_headers(dict(request.headers)), tracing.step("answer a bid", "tool", company=who):
            return await call_next(request)  # type: ignore[no-any-return]

    return Starlette(routes=[*create_agent_card_routes(about), *create_jsonrpc_routes(handler, "/")],
                     middleware=[Middleware(BaseHTTPMiddleware, dispatch=door)])


if __name__ == "__main__":
    tracing.start(f"{os.environ.get('VENDOR', 'Ash')}-repairs")
    port = int(os.environ.get("PORT", "9101"))
    me = os.environ.get("VENDOR", "Ash")
    uvicorn.run(build(me, os.environ.get("PUBLIC_URL", f"http://localhost:{port}/")), host="0.0.0.0", port=port, log_level="warning")
