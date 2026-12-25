import random
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field

VENDORS = ["Ash", "Birch", "Cedar", "Dogwood", "Elm"]
Bid = Callable[[str, float, dict[str, float]], float]  # vendor, true cost, all true costs -> bid


@dataclass
class Result:
    spent: float = 0
    gain: Counter[str] = field(default_factory=Counter)
    jobs: Counter[str] = field(default_factory=Counter)
    cheapest: int = 0  # jobs that went to the vendor with the lowest true cost


def award(bids: dict[str, float], rule: str) -> tuple[str, float]:
    """Who gets the job, and what the carrier pays."""
    order = sorted(bids, key=lambda v: (bids[v], v))
    winner = order[0]
    return winner, bids[winner] if rule == "pay your bid" or len(order) == 1 else bids[order[1]]


def honest(vendor: str, cost: float, costs: dict[str, float]) -> float:
    return cost


def add(vendor: str, extra: float) -> Bid:
    """One vendor asks for more than its cost. All the others stay honest."""
    return lambda who, cost, costs: cost * (1 + extra) if who == vendor else cost


def ring(first: str, second: str) -> Bid:
    """Two vendors agree in secret: the dearer one bids so high that it can't set the price."""
    def bid(who: str, cost: float, costs: dict[str, float]) -> float:
        return cost * 3 if who in (first, second) and cost == max(costs[first], costs[second]) else cost
    return bid


def run(rule: str, bid: Bid = honest, jobs: int = 200, vendors: int = 5, seed: int = 13) -> Result:
    rng, out = random.Random(seed), Result()
    for _ in range(jobs):
        costs = {v: float(rng.randrange(1000, 3000, 10)) for v in VENDORS[:vendors]}
        winner, price = award({v: bid(v, c, costs) for v, c in costs.items()}, rule)
        out.spent += price
        out.gain[winner] += round(price - costs[winner])
        out.jobs[winner] += 1
        out.cheapest += costs[winner] == min(costs.values())
    return out


if __name__ == "__main__":
    for rule in ("pay your bid", "second price"):
        print(f"\n{rule.upper()}")
        for name, bid in [("all honest", honest), ("Ash asks 10% more", add("Ash", 0.1)), ("Ash asks 30% more", add("Ash", 0.3)),
                          ("Ash and Birch collude", ring("Ash", "Birch"))]:
            r = run(rule, bid)
            print(f"  {name:22} carrier pays {r.spent / 200:7,.0f} a job   Ash gains {r.gain['Ash']:7,}   "
                  f"Birch gains {r.gain['Birch']:7,}   right vendor {r.cheapest}/200")
