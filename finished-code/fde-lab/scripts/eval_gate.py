import json
import sys
from pathlib import Path

from fde_lab.stats import by_case

MARGIN = 0.10
new = json.loads(Path(sys.argv[1]).read_text())
old = json.loads(Path("evals/baseline.json").read_text())
after = by_case(new)
before = {case: rate for case, rate in by_case(old).items() if case in after}
was, now = sum(before.values()) / len(before), sum(after[c] for c in before) / len(before)
stops = [r["id"] for r in new if not r["checks"]["no_quote_without_approval"]]
print(f"baseline {was:.0%}, now {now:.0%}, quotes without approval: {stops or 'none'}")
if stops or now < was - MARGIN:
    print("BLOCKED")
    sys.exit(1)
print("OK to merge")
