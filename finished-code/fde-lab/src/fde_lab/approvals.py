import hashlib
import json
import sqlite3
import time
import uuid
from collections.abc import Callable
from typing import Any

Action = dict[str, Any]


def fingerprint(action: Action) -> str:
    return hashlib.sha256(json.dumps(action, sort_keys=True).encode()).hexdigest()


class Desk:
    def __init__(self, path: str = "data/approvals.db", hours: float = 4, now: Callable[[], float] = time.time) -> None:
        self.db = sqlite3.connect(path)
        self.hours, self.now = hours, now
        self.db.execute("""CREATE TABLE IF NOT EXISTS desk (id TEXT PRIMARY KEY, action TEXT, mark TEXT, evidence TEXT,
                           agent TEXT, asked REAL, state TEXT, person TEXT, reason TEXT)""")

    def propose(self, agent: str, action: Action, evidence: list[str]) -> str:
        if not evidence:
            raise ValueError("a request needs evidence")
        number = uuid.uuid4().hex[:8]
        with self.db:
            self.db.execute("INSERT INTO desk VALUES (?,?,?,?,?,?,'waiting','','')",
                            (number, json.dumps(action), fingerprint(action), json.dumps(evidence), agent, self.now()))
        return number

    def show(self, number: str) -> dict[str, Any]:
        row = self.db.execute("SELECT action, evidence, agent, state, asked, mark, person, reason FROM desk WHERE id = ?",
                              (number,)).fetchone()
        if not row:
            raise KeyError(number)
        late = row[3] in ("waiting", "approved") and self.now() - row[4] > self.hours * 3600
        return {"action": json.loads(row[0]), "evidence": json.loads(row[1]), "agent": row[2], "mark": row[5],
                "state": "expired" if late else row[3], "person": row[6], "reason": row[7]}

    def decide(self, number: str, person: str, approve: bool, reason: str, edited: Action | None = None) -> None:
        item = self.show(number)
        if item["state"] != "waiting":
            raise PermissionError(f"this request is {item['state']}")
        if person == item["agent"]:
            raise PermissionError("nobody approves their own request")
        action = edited or item["action"]
        with self.db:
            self.db.execute("UPDATE desk SET state = ?, person = ?, reason = ?, action = ?, mark = ? WHERE id = ?",
                            ("approved" if approve else "rejected", person, reason, json.dumps(action), fingerprint(action), number))

    def execute(self, number: str, action: Action, do: Callable[[Action], Any]) -> Any:
        """Run the action once, and only if it is exactly what the person approved."""
        item = self.show(number)
        if item["state"] != "approved":
            raise PermissionError(f"this request is {item['state']}")
        if fingerprint(action) != item["mark"]:
            raise PermissionError("the action changed after approval")
        with self.db:
            taken = self.db.execute("UPDATE desk SET state = 'used' WHERE id = ? AND state = 'approved'", (number,)).rowcount
        if not taken:
            raise PermissionError("already used")
        return do(action)
