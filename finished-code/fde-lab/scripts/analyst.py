import csv
import io
import random
import sys
from typing import Any

from fde_lab.agent import run
from fde_lab.sandbox import run_code
from fde_lab.tools import spec


def claims_file() -> str:
    rng, out = random.Random(15), io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["claim", "cause", "days_open", "paid"])
    for i in range(400):
        cause = rng.choice(["water", "fire", "wind", "theft"])
        writer.writerow([f"C-{i}", cause, rng.randrange(2, 90), rng.randrange(5, 200) * 100 * (3 if cause == "fire" else 1)])
    return out.getvalue()


def python(code: str) -> dict[str, Any]:
    print("\n--- the agent's code\n" + code)
    result = run_code(code, {"claims.csv": claims_file()}, "analysis")
    print("--- result\n" + result["output"][:600])
    return {"ok": result["ok"], "output": result["output"]}


question = " ".join(sys.argv[1:]) or "Which cause costs most on average, and what is the median number of days open for it?"
answer = run(question, system="Answer questions about claims.csv by writing Python. Always print what you need. Only use what your code printed.",
             tools={"tools": [spec("python", "Run Python. The file claims.csv is in the current folder: claim, cause, days_open, paid.", code="string")]},
             registry={"python": python})
print("\nANSWER:", answer["answer"])
