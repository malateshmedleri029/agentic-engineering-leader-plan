import json
import math
import os
import time
import uuid

import boto3
from botocore.config import Config

client = boto3.client("bedrock-agentcore", config=Config(read_timeout=120, retries={"max_attempts": 0}))
BODY = json.dumps({"prompt": "Please quote Oak Mill at 1 Main St, Dayton."}).encode()


def call(session: str) -> float:
    began = time.perf_counter()
    client.invoke_agent_runtime(agentRuntimeArn=os.environ["AGENT_ARN"], qualifier="prod", runtimeSessionId=session,
                                contentType="application/json", accept="application/json", payload=BODY)["response"].read()
    return time.perf_counter() - began


def percentile(values: list[float], share: float) -> float:
    return sorted(values)[math.ceil(share * len(values)) - 1]


cold = [call(f"cold-{uuid.uuid4()}") for _ in range(10)]
same = f"warm-{uuid.uuid4()}"
call(same)
warm = [call(same) for _ in range(20)]
print(f"{'':6}{'calls':>6}{'p50':>8}{'p95':>8}{'worst':>8}")
for name, values in (("cold", cold), ("warm", warm)):
    print(f"{name:6}{len(values):>6}{percentile(values, .5):>8.2f}{percentile(values, .95):>8.2f}{max(values):>8.2f}")
