import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from fde_lab.privacy import redact

START = "0" * 64


def seal(record: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


class Audit:
    def __init__(self, path: str = "data/audit.jsonl") -> None:
        self.path = Path(path)

    def records(self) -> list[dict[str, Any]]:
        return [json.loads(line) for line in self.path.read_text().splitlines()] if self.path.exists() else []

    def add(self, claim: str, who: str, what: str, evidence: list[str], policy: str, result: str, names: list[str]) -> None:
        old = self.records()
        record = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "claim": claim, "who": who, "what": redact(what, names),
                  "evidence": [redact(e, names) for e in evidence], "policy": policy, "result": redact(result, names),
                  "before": old[-1]["seal"] if old else START}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as file:
            file.write(json.dumps({**record, "seal": seal(record)}) + "\n")

    def intact(self) -> bool:
        before = START
        for record in self.records():
            body = {k: v for k, v in record.items() if k != "seal"}
            if body["before"] != before or seal(body) != record["seal"]:
                return False
            before = record["seal"]
        return True

    def explain(self, claim: str) -> str:
        return "\n".join(f"{r['at']}: {r['who']} - {r['what']}. Result: {r['result']}. Rule: {r['policy']}. "
                         f"Evidence: {'; '.join(r['evidence'])}" for r in self.records() if r["claim"] == claim)


if __name__ == "__main__":
    log = Audit()
    print(log.explain(sys.argv[1]) or "No records.")
    print("Chain intact:", log.intact())
