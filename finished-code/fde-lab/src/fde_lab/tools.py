from collections.abc import Callable
from typing import Any

POLICIES = {
    "P-100": {"holder": "Ana Ruiz", "covers": ["flood", "fire"], "deductible_pct": 2, "limit": 200000},
    "P-200": {"holder": "Ben Cole", "covers": ["fire", "theft"], "deductible_pct": 1, "limit": 150000},
}


def lookup_policy(policy_id: str) -> dict[str, Any]:
    if policy_id not in POLICIES:
        raise ValueError(f"no policy {policy_id}. Known IDs look like P-100.")
    return POLICIES[policy_id]


def estimate_deductible(limit: float, deductible_pct: float) -> dict[str, float]:
    return {"deductible": round(limit * deductible_pct / 100, 2)}


REGISTRY: dict[str, Callable[..., Any]] = {"lookup_policy": lookup_policy, "estimate_deductible": estimate_deductible}


def spec(name: str, description: str, **fields: str) -> dict[str, Any]:
    return {"toolSpec": {
        "name": name,
        "description": description,
        "inputSchema": {"json": {
            "type": "object",
            "properties": {key: {"type": kind} for key, kind in fields.items()},
            "required": list(fields),
        }},
    }}


TOOLS = {"tools": [
    spec("lookup_policy", "Get a policy's holder, covers, limit and deductible percent by its ID.",
         policy_id="string"),
    spec("estimate_deductible", "Work out the deductible in dollars. Look the policy up first.",
         limit="number", deductible_pct="number"),
]}
