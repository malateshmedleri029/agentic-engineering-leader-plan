import csv
import json
from pathlib import Path

rows = json.loads(Path("evals/runs/base.json").read_text())[:40]
with open("evals/labels.csv", "w", newline="") as file:
    out = csv.writer(file)
    out.writerow(["id", "email", "note", "grounded", "complete", "clear"])
    for number, row in enumerate(rows):
        note = row["trace"]["note"]
        if number in (4, 14, 24):
            note = note.split(".")[0] + ". The building also had a fire in 2019."
        out.writerow([row["id"], row["trace"]["email"], note, "", "", ""])
print("Fill in the last three columns with 1 for pass or 0 for fail.")
