import os
import sys
from typing import Any

import pytest

if "RUN_DB_TESTS" not in os.environ:
    pytest.skip("needs the database", allow_module_level=True)

from starlette.testclient import TestClient

from fde_lab import hub_db
from fde_lab.hub import http_app

sys.path.insert(0, "scripts")
from make_token import make

READ, BOTH = "claims.read", "claims.read claims.write"


@pytest.fixture(scope="module")
def client() -> Any:
    hub_db.seed()
    with TestClient(http_app(), base_url="http://localhost:8080") as running:
        yield running


def call(client: TestClient, token: str, tool: str, **arguments: Any) -> tuple[int, str]:
    meta = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {},
            "io.modelcontextprotocol/clientInfo": {"name": "test", "version": "1"}}
    headers = {"Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2026-07-28",
               "Mcp-Method": "tools/call", "Mcp-Name": tool, "Authorization": f"Bearer {token}"}
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": arguments, "_meta": meta}}
    reply = client.post("/mcp", json=body, headers=headers)
    return reply.status_code, reply.text


@pytest.mark.parametrize("token", [
    "", "nonsense", make("ana", READ, minutes=-1), make("ana", READ, audience="http://other/mcp"),
    make("ana", READ, issuer="https://evil.example.com")])
def test_bad_tokens_stop_at_the_door(client: TestClient, token: str) -> None:
    assert call(client, token, "get_policy", policy_id="P-100")[0] == 401


def test_read_token_cannot_write(client: TestClient) -> None:
    status, text = call(client, make("ana", READ), "create_task", about="P-100", note="Call")
    assert status == 200 and "needs the scope claims.write" in text
    assert "task_id" in call(client, make("ana", BOTH), "create_task", about="P-100", note="Call")[1]


def test_ana_cannot_see_the_south_team(client: TestClient) -> None:
    assert "Holder 5" not in call(client, make("ana", READ), "get_policy", policy_id="P-500")[1]
    assert "Holder 5" in call(client, make("ben", READ), "get_policy", policy_id="P-500")[1]
