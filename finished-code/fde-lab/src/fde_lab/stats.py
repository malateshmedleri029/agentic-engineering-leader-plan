import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

Rows = list[dict[str, Any]]


def by_case(rows: Rows) -> dict[str, float]:
    groups: dict[str, list[bool]] = defaultdict(list)
    for row in rows:
        groups[row["id"]].append(row["ok"])
    return {case: sum(oks) / len(oks) for case, oks in groups.items()}


def interval(values: list[float], draws: int = 5000, seed: int = 1) -> tuple[float, float]:
    """The middle 95% of averages when we draw the same number of cases again and again."""
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(draws))
    return means[int(draws * 0.025)], means[int(draws * 0.975) - 1]


def always(rows: Rows) -> float:
    rates = by_case(rows).values()
    return sum(rate == 1 for rate in rates) / len(rates)


def compare(old: Rows, new: Rows) -> tuple[float, float, float]:
    """Average change on the cases that both runs share, with its interval."""
    a, b = by_case(old), by_case(new)
    change = [b[case] - a[case] for case in a if case in b]
    return sum(change) / len(change), *interval(change)


if __name__ == "__main__":
    runs = [json.loads(Path(name).read_text()) for name in sys.argv[1:3]]
    for name, rows in zip(sys.argv[1:], runs):
        rates = list(by_case(rows).values())
        low, high = interval(rates)
        print(f"{name}: {sum(rates) / len(rates):.1%} ({low:.1%} to {high:.1%}), right every time: {always(rows):.1%}")
    if len(runs) == 2:
        mean, low, high = compare(*runs)
        verdict = "a real gain" if low > 0 else "a real loss" if high < 0 else "could be noise"
        print(f"change {mean:+.1%} ({low:+.1%} to {high:+.1%}): {verdict}")
