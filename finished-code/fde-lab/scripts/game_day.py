import base64
import json
import random
import sys
import time
from pathlib import Path

from fde_lab import register

SECRET = Path("data/game-day.txt")


def no_owner() -> str:
    agents = register.load()
    agents["payer"].owner = ""
    register.save(agents)
    return "The payer agent lost its owner."


def budget() -> str:
    goals = json.loads(Path("data/slo.json").read_text())
    goals[0]["burn"] = 14.2
    Path("data/slo.json").write_text(json.dumps(goals))
    return "Wrong outcomes rose sharply."


def log() -> str:
    file = Path("data/audit.jsonl")
    file.write_text(file.read_text().replace("stopped", "started", 1))
    return "Someone changed an old line in the audit log."


def expensive() -> str:
    agents = register.load()
    agents["claims-team"].dollars_a_month *= 9
    register.save(agents)
    return "The claims team costs nine times more than last month."


if sys.argv[1] == "break":  # your friend runs this, and says nothing
    chosen = random.sample([no_owner, budget, log, expensive], 2)
    SECRET.write_text(base64.b64encode(json.dumps({"at": time.time(), "what": [f() for f in chosen]}).encode()).decode())
    print("Two things are broken. The clock is running.")
else:
    told = json.loads(base64.b64decode(SECRET.read_text()))
    print(f"{(time.time() - told['at']) / 60:.1f} minutes")
    print("\n".join(told["what"]))
