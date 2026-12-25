import json
import sys
import time
import uuid

import boto3

arn, question = sys.argv[1], sys.argv[2]
client = boto3.client("bedrock-agentcore")
began = time.perf_counter()
reply = client.invoke_agent_runtime(
    agentRuntimeArn=arn,
    runtimeSessionId=f"session-{uuid.uuid4()}",
    contentType="application/json",
    accept="text/event-stream",
    payload=json.dumps({"prompt": question}).encode(),
)
text, usage = "", {}
for line in reply["response"].iter_lines():
    if not line.startswith(b"data: "):
        continue
    event = json.loads(line[6:])
    body = event.get("event", {}) if isinstance(event, dict) else {}
    text += body.get("contentBlockDelta", {}).get("delta", {}).get("text", "")
    for key, value in body.get("metadata", {}).get("usage", {}).items():
        usage[key] = usage.get(key, 0) + value
print(text)
print(f"{time.perf_counter() - began:.1f}s", usage)
