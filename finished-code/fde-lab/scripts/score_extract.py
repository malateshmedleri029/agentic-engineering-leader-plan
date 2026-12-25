import json
from collections import Counter
from pathlib import Path

from fde_lab.extract import extract

rows = json.loads(Path("data/emails.json").read_text())
right: Counter[str] = Counter()
for row in rows:
    found = extract(row["email"])
    for name, expected in row["expect"].items():
        actual = getattr(found, name) if found else None
        right[name] += actual == expected
        if actual != expected:
            print(f"wrong {name}: expected {expected!r}, got {actual!r}")
for name in rows[0]["expect"]:
    print(f"{name:12}{right[name] / len(rows):.0%}")
