import json
import os
import uuid
from typing import Any

import boto3  # type: ignore[import-untyped]
from botocore.config import Config  # type: ignore[import-untyped]

from fde_lab.uw_agent import Trace


def triage(email: str, client: Any = None) -> Trace:
    """Run one case on a deployed agent. Set AGENT_ARN, and AGENT_ENDPOINT if it isn't prod."""
    client = client or boto3.client("bedrock-agentcore", config=Config(read_timeout=120))
    reply = client.invoke_agent_runtime(
        agentRuntimeArn=os.environ["AGENT_ARN"],
        qualifier=os.environ.get("AGENT_ENDPOINT", "prod"),
        runtimeSessionId=f"eval-{uuid.uuid4()}",
        contentType="application/json",
        accept="application/json",
        payload=json.dumps({"prompt": email}).encode(),
    )
    return Trace.model_validate(json.loads(reply["response"].read()))
