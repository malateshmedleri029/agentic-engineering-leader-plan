import json
import math
import sys
from pathlib import Path

from fde_lab.stats import always, by_case, interval

print(f"{'version':10}{'success':>9}{'range':>16}{'always':>8}{'tokens':>8}{'p95 sec':>9}")
for name in sys.argv[1:]:
    rows = json.loads(Path(f"evals/runs/{name}.json").read_text())
    rates = list(by_case(rows).values())
    low, high = interval(rates)
    seconds = sorted(r["trace"]["seconds"] for r in rows)
    tokens = sum(r["trace"]["tokens"] for r in rows) / len(rows)
    print(f"{name:10}{sum(rates) / len(rates):>9.1%}{f'{low:.0%} to {high:.0%}':>16}{always(rows):>8.0%}"
          f"{tokens:>8.0f}{seconds[math.ceil(.95 * len(seconds)) - 1]:>9.1f}")
