import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

PRICE = {"in": 0.30, "out": 2.50}  # dollars for a million tokens. Look up today's price for your model.


def spans(node: Any) -> Iterator[dict[str, Any]]:
    """Find every part of a trace that counts tokens, wherever the tool puts it."""
    if isinstance(node, str) and node[:1] in "{[":
        try:
            node = json.loads(node)
        except json.JSONDecodeError:
            return
    if isinstance(node, dict):
        about = node.get("attributes", {})
        if isinstance(about, dict) and "gen_ai.usage.input_tokens" in about:
            yield {"name": str(node.get("name", "?")), "id": node.get("spanId") or id(node), "in": int(about["gen_ai.usage.input_tokens"]),
                   "out": int(about.get("gen_ai.usage.output_tokens", 0))}
        for value in node.values():
            yield from spans(value)
    elif isinstance(node, list):
        for value in node:
            yield from spans(value)


rows = []
for file in map(Path, sys.argv[1:]):
    found = {s["id"]: s for s in spans(json.loads(file.read_text()))}.values()
    models = [s for s in found if not s["name"].startswith("invoke_agent")]  # the agent's own span repeats the sum of its parts
    cost = sum(s["in"] * PRICE["in"] + s["out"] * PRICE["out"] for s in models) / 1e6
    rows.append((cost, file.name, sorted(models, key=lambda s: -(s["in"] * PRICE["in"] + s["out"] * PRICE["out"]))))
for cost, name, models in sorted(rows, key=lambda r: -r[0]):
    print(f"${cost:.5f}  {name}  {len(models)} model calls")
    for s in models[:3]:
        print(f"           {s['name'][:40]:42} in {s['in']:6}  out {s['out']:5}")
