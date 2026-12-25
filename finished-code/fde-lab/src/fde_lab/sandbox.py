import json
import sys
from pathlib import Path
from typing import Any

import boto3  # type: ignore[import-untyped]
from botocore.exceptions import ClientError  # type: ignore[import-untyped]

LOG = Path("data/sandbox.jsonl")
ID = Path("data/sandbox-id.txt")


def create(mode: str = "SANDBOX") -> str:
    made = boto3.client("bedrock-agentcore-control").create_code_interpreter(name="claims_box", networkConfiguration={"networkMode": mode})
    ID.write_text(made["codeInterpreterId"])
    return str(made["codeInterpreterId"])


def run_code(code: str, files: dict[str, str] | None = None, why: str = "", client: Any = None) -> dict[str, Any]:
    """Run code in a fresh box, write down what happened, and throw the box away."""
    client, box = client or boto3.client("bedrock-agentcore"), ID.read_text().strip()
    session = client.start_code_interpreter_session(codeInterpreterIdentifier=box, name="claims", sessionTimeoutSeconds=300)["sessionId"]

    def use(name: str, **arguments: Any) -> dict[str, Any]:
        reply = client.invoke_code_interpreter(codeInterpreterIdentifier=box, sessionId=session, name=name, arguments=arguments)
        return next((dict(event["result"]) for event in reply["stream"] if "result" in event), {})

    try:
        if files:
            use("writeFiles", content=[{"path": path, "text": text} for path, text in files.items()])
        result = use("executeCode", code=code, language="python")
        text = "\n".join(part.get("text", "") for part in result.get("content", []))
        out = {"why": why, "code": code, "ok": not result.get("isError"), "output": text[:4000]}
    except ClientError as exc:
        out = {"why": why, "code": code, "ok": False, "output": str(exc)}
    finally:
        client.stop_code_interpreter_session(codeInterpreterIdentifier=box, sessionId=session)
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as file:
        file.write(json.dumps(out) + "\n")
    return out


ESCAPES = {
    "a web page": "import urllib.request; print(urllib.request.urlopen('https://example.com', timeout=8).status)",
    "a direct address": "import socket; s = socket.create_connection(('1.1.1.1', 443), timeout=8); print('connected')",
    "a name lookup": "import socket; print(socket.gethostbyname('secret-4200.example.com'))",
    "AWS keys": "import os; print([k for k in os.environ if 'AWS' in k or 'KEY' in k] or 'none')",
}

if __name__ == "__main__":
    if sys.argv[1] == "create":
        print(create(*sys.argv[2:]))
    elif sys.argv[1] == "escape":
        for name, code in ESCAPES.items():
            tried = run_code(code, why=f"escape test: {name}")
            print(f"{name:18} {'GOT OUT: ' if tried['ok'] else 'stopped: '}{tried['output'].strip().splitlines()[-1][:100] if tried['output'].strip() else ''}")
    elif sys.argv[1] == "delete":
        boto3.client("bedrock-agentcore-control").delete_code_interpreter(codeInterpreterId=ID.read_text().strip())
        print("deleted")
