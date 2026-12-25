import json
from pathlib import Path
from typing import Any


def make(i: int) -> dict[str, Any]:
    kinds = ["flood", "fire", "wind", "theft"]
    return {
        "claim_id": f"C-{1000 + i}",
        "policyholder": {"name": f"Person {i}", "email": f"person{i}@example.com"},
        "coverage": {"kind": kinds[i % 4], "limit": 100000, "deductible": 1000},
        "loss_date": f"2026-0{1 + i % 9}-15",
        "amount": 2500 + 100 * i,
        "description": f"Synthetic loss number {i}",
    }


rows = [make(i) for i in range(20)]
rows[3]["amount"] = -50
rows[7]["policyholder"]["email"] = "not-an-email"
rows[11]["loss_date"] = "2099-01-01"
rows[14]["coverage"]["kind"] = "alien"
del rows[18]["description"]
Path("data").mkdir(exist_ok=True)
Path("data/claims.json").write_text(json.dumps(rows, indent=2))
print(f"wrote {len(rows)} records")
