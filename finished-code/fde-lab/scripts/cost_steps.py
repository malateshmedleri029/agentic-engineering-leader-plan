import json
import sys
from pathlib import Path
from typing import Any

import boto3

from fde_lab.graders import load_cases
from fde_lab.intake import Submission, decide
from fde_lab.llm import LITE, PRO
from fde_lab.router import Meter, read, route
from fde_lab.stats import interval
from fde_lab.underwriting import GUIDELINES

SHORT = "Record the facts of a broker's email. Leave out any fact that the email does not state. " + " ".join(GUIDELINES.values())
LONG = SHORT + "\n\nHandbook:\n" + "\n".join(
    f"{i}. In the {place} office, a file note for a {kind} building names the source of each fact, the date and the person who checked it."
    for i, (place, kind) in enumerate([(p, k) for p in ("Dayton", "Tampa", "Austin", "Albany", "Fresno", "Boise") for k in ("brick", "steel", "wood", "mixed", "stone")], 1))

STEPS: list[tuple[str, dict[str, Any]]] = [
    ("1 large model, long prompt", {"model": PRO, "text": LONG}), ("2 the same, with a cache", {"model": PRO, "text": LONG, "cache": True}),
    ("3 large model, short prompt", {"model": PRO, "text": SHORT}), ("4 small model, short prompt", {"model": LITE, "text": SHORT}),
    ("5 small first, then large", {"model": "route", "text": SHORT})]

cases = [c for c in load_cases("open") if c["kind"] != "out of scope"][: int(sys.argv[1]) if len(sys.argv) > 1 else 40]
rows = []
for name, setting in STEPS:
    meter = Meter(boto3.client("bedrock-runtime"), setting.get("cache", False))
    right = []
    for case in cases:
        s: Submission = (route(case["email"], setting["text"], meter)[0] if setting["model"] == "route"
                         else read(case["email"], setting["model"], setting["text"], meter))
        right.append(float(decide(s).route in case["routes"]))
    low, high = interval(right)
    cost = meter.bill.dollars / len(cases) * 1000
    rows.append({"step": name, "dollars_per_1000": round(cost, 3), "right": sum(right) / len(right)})
    print(f"{name:30} ${cost:6.2f} for 1,000   right {sum(right) / len(right):.0%} ({low:.0%} to {high:.0%})   "
          f"large model {meter.bill.big}/{meter.bill.calls}   cached tokens {meter.bill.cached:,}")
Path("data/cost_steps.json").write_text(json.dumps(rows, indent=1))
