import socket
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from fde_lab import access, hub_db

server = MCPServer("underwriting-claims-hub", **access.options())


@server.tool()
def get_policy(policy_id: str) -> dict[str, Any]:
    """Get one policy: holder, covers, limit and deductible percent. IDs look like P-100."""
    found = hub_db.policy(policy_id, access.person("claims.read"))
    if not found:
        raise ToolError(f"No policy {policy_id} that you may see. IDs look like P-100.")
    return found


@server.tool()
def get_submission(submission_id: str) -> dict[str, Any]:
    """Get one new-business submission: insured, building type, size and sprinklers. IDs look like S-1."""
    found = hub_db.submission(submission_id, access.person("claims.read"))
    if not found:
        raise ToolError(f"No submission {submission_id} that you may see. IDs look like S-1.")
    return found


@server.tool()
def search_claims(building: str, cause: str = "", handle: str = "") -> dict[str, Any]:
    """Find past claims for similar buildings, largest first, with the lesson learned. No personal details.

    building: brick or wood. cause: water, fire, theft, wind, or empty for all.
    To see more, pass the next_handle from the last result as handle.
    """
    if building not in ("brick", "wood"):
        raise ToolError("building must be brick or wood.")
    try:
        return hub_db.similar_claims(building, cause, access.person("claims.read"), handle)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc


@server.tool()
def create_task(about: str, note: str) -> dict[str, int]:
    """Create a follow-up task for the person who is signed in. about: a policy or submission ID."""
    return {"task_id": hub_db.add_task(access.person("claims.write"), about, note)}


def http_app() -> ASGIApp:
    """The server for the network. A header says which copy answered."""
    app = server.streamable_http_app(json_response=True, stateless_http=True, host="0.0.0.0")
    name = socket.gethostname().encode()

    async def wrapped(scope: Scope, receive: Receive, send: Send) -> None:
        async def tagged(message: Message) -> None:
            if message["type"] == "http.response.start":
                message["headers"] = [*message["headers"], (b"x-served-by", name)]
            await send(message)
        await app(scope, receive, tagged if scope["type"] == "http" else send)

    return wrapped


if __name__ == "__main__":
    server.run()
