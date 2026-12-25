import json
from pathlib import Path

from fde_lab.intake import handle

rows = json.loads(Path("data/submissions.json").read_text())
right = 0
for number, row in enumerate(rows, 1):
    outcome = handle(row["email"])
    good = outcome.route == row["route"] and row["reason"] in " ".join(outcome.reasons)
    right += good
    print("ok  " if good else "MISS", number, outcome.route, outcome.reasons)
print(f"{right}/{len(rows)} right")
