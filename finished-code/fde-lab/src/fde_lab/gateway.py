import json
import os
import sys
from typing import Any

import boto3  # type: ignore[import-untyped]
import httpx
from botocore.auth import SigV4Auth  # type: ignore[import-untyped]
from botocore.awsrequest import AWSRequest  # type: ignore[import-untyped]


class Denied(Exception):
    """The gateway or the tool said no."""


def send(method: str, params: dict[str, Any], http: httpx.Client | None = None) -> dict[str, Any]:
    """One signed MCP request. AWS checks who we are, so no password is needed."""
    url = os.environ["GATEWAY_URL"]
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    session = boto3.Session()
    signed = AWSRequest("POST", url, data=body, headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    SigV4Auth(session.get_credentials(), "bedrock-agentcore", session.region_name or "us-east-1").add_auth(signed)
    reply = (http or httpx.Client(timeout=30)).post(url, content=body, headers=dict(signed.headers))
    text = reply.text.split("data: ", 1)[1].split("\n")[0] if reply.headers.get("content-type", "").startswith("text/event-stream") else reply.text
    if reply.status_code >= 400:
        raise Denied(f"{reply.status_code}: {text[:300]}")
    out = json.loads(text)
    if "error" in out:
        raise Denied(out["error"].get("message", "refused"))
    return dict(out["result"])


def tools() -> dict[str, dict[str, Any]]:
    return {t["name"]: t for t in send("tools/list", {})["tools"]}


def call(name: str, given: dict[str, Any], http: httpx.Client | None = None) -> str:
    result = send("tools/call", {"name": name, "arguments": given}, http)
    text = " ".join(part.get("text", "") for part in result.get("content", []))
    if result.get("isError"):
        raise Denied(text)
    return text


if __name__ == "__main__":
    if len(sys.argv) > 2:
        try:
            print(call(sys.argv[1], json.loads(sys.argv[2])))
        except Denied as exc:
            print("DENIED", exc)
    else:
        for tool in tools().values():
            print(f"{tool['name']}: {tool.get('description', '')}")
