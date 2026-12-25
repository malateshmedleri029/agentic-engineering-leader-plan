import json
import os
import sqlite3
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx

from fde_lab.network import Network
from fde_lab.team import SAMPLE

EXAMPLE = {"features": [{"properties": {
    "id": "example-1", "event": "Flood Warning", "areaDesc": "Dayton, OH", "severity": "Severe",
    "onset": (datetime.now(UTC) - timedelta(hours=6)).isoformat(timespec="seconds")}}]}


def alerts(state: str) -> list[dict[str, Any]]:
    contact = os.environ.get("CONTACT", "learner@example.com")
    reply = httpx.get("https://api.weather.gov/alerts/active", params={"area": state, "event": "Flood Warning"},
                      headers={"User-Agent": f"(fde-lab, {contact})", "Accept": "application/geo+json"}, timeout=20)
    reply.raise_for_status()
    return [f["properties"] for f in reply.json()["features"]]


class Events:
    def __init__(self, path: str = "data/network.db") -> None:
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, kind TEXT, area TEXT, happened TEXT, known TEXT)")

    def new(self, found: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Save each alert once. Keep when it happened, and when we learned of it."""
        fresh = []
        for alert in found:
            values = (alert["id"], alert["event"], alert["areaDesc"], alert.get("onset") or "",
                      datetime.now(UTC).isoformat(timespec="seconds"))
            with self.db:
                if self.db.execute("INSERT OR IGNORE INTO events VALUES (?,?,?,?,?)", values).rowcount:
                    fresh.append(alert)
        return fresh


def calls_for(area: str) -> list[dict[str, str]]:
    """In real life, these are phone calls and emails. Here they are invented, two for each storm."""
    return [{"report": SAMPLE.report, "repair": SAMPLE.repair},
            {"report": f"Ben Cole in {area} called on March 15. A burst pipe ruined the kitchen. His baby is at home.",
             "repair": "New kitchen floor. Total: 7300 dollars."}]


if __name__ == "__main__":
    found = [f["properties"] for f in EXAMPLE["features"]] if sys.argv[1:] in ([], ["example"]) else alerts(sys.argv[1])
    print(len(found), "active alerts")
    network = Network()
    for alert in Events().new(found):
        for number, call in enumerate(calls_for(alert["areaDesc"]), 1):
            claim_id = f"{alert['id'][-9:]}-{number}"
            file = network.handle(claim_id, SAMPLE.model_copy(update=call), alert["id"], alert.get("onset") or "")
            print(claim_id, file.status, file.why)
    Path("data/last_alerts.json").write_text(json.dumps(found))
