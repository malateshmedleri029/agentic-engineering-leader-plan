"""Time until the first word, and until the last one, on a real model. The same question, asked in four ways."""
import sys
import time
from typing import Any

import boto3  # type: ignore[import-untyped]

from fde_lab.llm import LITE, PRO
from fde_lab.speed import percentile

HANDBOOK = "\n".join(f"Rule {n}: buildings above {n * 1000} square feet need a check of sprinklers, exits and wiring." for n in range(1, 121))
QUESTION = "A 30,000 square foot warehouse has no sprinklers. What must the underwriter check?"


def once(client: Any, model: str, cache: bool, words: int) -> tuple[float, float, int]:
    system: list[dict[str, Any]] = [{"text": HANDBOOK}]
    if cache:
        system.append({"cachePoint": {"type": "default"}})
    began, first, cached = time.perf_counter(), 0.0, 0
    reply = client.converse_stream(modelId=model, system=system, messages=[{"role": "user", "content": [{"text": f"{QUESTION} Use at most {words} words."}]}],
                                   inferenceConfig={"temperature": 0, "maxTokens": words * 3})
    for event in reply["stream"]:
        if "contentBlockDelta" in event and not first:
            first = time.perf_counter() - began
        if "metadata" in event:
            cached = event["metadata"]["usage"].get("cacheReadInputTokens", 0)
    return first, time.perf_counter() - began, cached


def main(count: int) -> None:
    client = boto3.client("bedrock-runtime")  # one client for all calls, so that the connection stays open
    print(f"{'way':34}{'first word':>12}{'done':>8}{'slowest':>9}{'cached':>8}")
    for name, model, cache, words in (("large model, long answer", PRO, False, 200), ("small model, long answer", LITE, False, 200),
                                      ("small model, short answer", LITE, False, 50), ("and the handbook is cached", LITE, True, 50)):
        rows = [once(client, model, cache, words) for _ in range(count + 1)][1:]  # the first call warms up
        print(f"{name:34}{percentile([r[0] for r in rows], .5):>10.2f} s{percentile([r[1] for r in rows], .5):>6.2f} s{max(r[1] for r in rows):>7.2f} s{rows[-1][2]:>8}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
