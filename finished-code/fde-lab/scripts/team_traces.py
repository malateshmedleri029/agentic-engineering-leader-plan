import json
import sys
from pathlib import Path

from fde_lab.topologies import make_cases, peers, supervisor, verdict

design = {"peers": peers, "supervisor": supervisor}[sys.argv[1]]
out = Path(f"data/team-{sys.argv[1]}.md")
lines, failed = [], 0
for case in make_cases(30):
    broken = case.number % 3 == 0
    try:
        text, _ = design(case, broken)
    except Exception as exc:  # noqa: BLE001 - a crash is a failure to label
        text = f"crash: {exc}"
    ok = verdict(text) == case.answer
    failed += not ok
    lines += [f"## {case.number}. {'ok' if ok else 'FAILED'}", f"Right answer: {case.answer}. Tool broken: {broken}.",
              f"Facts: {json.dumps(case.model_dump())}", "", text, "", "Label: " + ("" if ok else "?"), ""]
out.write_text("\n".join(lines))
print(f"{failed} of 30 failed. Read {out}")
