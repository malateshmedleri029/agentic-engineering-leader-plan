import os
import sys
from collections import Counter

import httpx

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080/mcp"
meta = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {},
        "io.modelcontextprotocol/clientInfo": {"name": "spread", "version": "1"}}
headers = {"Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2026-07-28",
           "Mcp-Method": "tools/call", "Mcp-Name": "search_claims"}
if os.environ.get("HUB_TOKEN"):
    headers["Authorization"] = f"Bearer {os.environ['HUB_TOKEN']}"
served, handle, bad = Counter[str](), "", 0
for number in range(30):
    body = {"jsonrpc": "2.0", "id": number, "method": "tools/call", "params": {
        "name": "search_claims", "arguments": {"building": "brick", "handle": handle}, "_meta": meta}}
    reply = httpx.post(url, json=body, headers=headers, timeout=10)
    result = reply.json().get("result", {}) if reply.status_code == 200 else {}
    bad += not result or result.get("isError", False)
    handle = (result.get("structuredContent") or {}).get("next_handle", "")
    served[reply.headers.get("x-served-by", "?")] += 1
print(dict(served), "failed:", bad)
