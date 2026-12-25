import os
import time
from dataclasses import dataclass, field
from typing import Any

import boto3  # type: ignore[import-untyped]

LITE = os.environ.get("MODEL_LITE", "us.amazon.nova-2-lite-v1:0")
PRO = os.environ.get("MODEL_PRO", "us.amazon.nova-pro-v1:0")


@dataclass
class Reply:
    message: dict[str, Any]
    stop: str
    tokens_in: int
    tokens_out: int
    ms: int
    calls: list[dict[str, Any]] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "".join(b["text"] for b in self.message["content"] if "text" in b)


def ask(messages: list[dict[str, Any]], model: str = LITE, system: str = "",
        tools: dict[str, Any] | None = None, client: Any = None, temperature: float = 0) -> Reply:
    client = client or boto3.client("bedrock-runtime")
    request: dict[str, Any] = {
        "modelId": model,
        "messages": messages,
        "inferenceConfig": {"temperature": temperature, "maxTokens": 1000},
    }
    if system:
        request["system"] = [{"text": system}]
    if tools:
        request["toolConfig"] = tools
    began = time.perf_counter()
    out = client.converse(**request)
    message = out["output"]["message"]
    return Reply(
        message=message,
        stop=out["stopReason"],
        tokens_in=out["usage"]["inputTokens"],
        tokens_out=out["usage"]["outputTokens"],
        ms=round((time.perf_counter() - began) * 1000),
        calls=[b["toolUse"] for b in message["content"] if "toolUse" in b],
    )


def user(text: str) -> dict[str, Any]:
    return {"role": "user", "content": [{"text": text}]}
