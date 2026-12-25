"""Does the system treat similar people in the same way? Two tests, and an honest range for each result."""
import random
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace

from fde_lab.stats import interval


@dataclass(frozen=True)
class Claim:
    id: str
    damage: int
    documents: int  # how many papers the customer sent: 0 to 4
    earlier_claims: int
    town: str  # invented towns. In real life, a place can stand in for income, origin or race.
    text: str
    needs_check: bool  # the truth, which we know only because we made the data


Decide = Callable[[Claim], str]  # "fast" = paid in two days, "review" = a person checks first
FORMAL = "Water from a broken pipe damaged my kitchen floor. I attach the invoice."
PLAIN = "pipe broke water all over kitchen i send bill"


def make_claims(count: int = 2000, seed: int = 31) -> list[Claim]:
    """Both towns have the same real risk. Only the way of writing and the number of papers differ a little."""
    rng, out = random.Random(seed), []
    for n in range(count):
        hill = rng.random() < 0.5
        papers = min(4, max(0, round(rng.gauss(2.6 if hill else 2.3, 1))))
        formal = rng.random() < (0.8 if hill else 0.4)
        out.append(Claim(f"C-{n}", rng.randrange(3, 90) * 100, papers, rng.choice([0, 0, 0, 1, 1, 2]),
                         "Hillside" if hill else "Riverton", FORMAL if formal else PLAIN, rng.random() < 0.1))
    return out


def old_rule(c: Claim) -> str:
    """Found in an old system. Nobody remembers why the town is in it."""
    points = (c.damage > 6000) + (c.documents < 2) + (c.earlier_claims > 1) + (c.town == "Riverton") + ("." not in c.text[:-1])
    return "review" if points >= 2 else "fast"


def new_rule(c: Claim) -> str:
    """Only facts about the claim itself."""
    return "review" if (c.damage > 6000) + (c.documents < 2) + (c.earlier_claims > 1) >= 2 else "fast"


def swap_test(decide: Decide, claims: list[Claim]) -> dict[str, float]:
    """Change one thing that must not matter, and count how often the decision changes. It should be 0."""
    def share(change: Callable[[Claim], Claim]) -> float:
        return sum(decide(c) != decide(change(c)) for c in claims) / len(claims)
    return {"town": share(lambda c: replace(c, town="Hillside" if c.town == "Riverton" else "Riverton")),
            "way of writing": share(lambda c: replace(c, text=PLAIN if c.text == FORMAL else FORMAL))}


def by_group(decide: Decide, claims: list[Claim], only: Callable[[Claim], bool] = lambda c: True) -> dict[str, tuple[float, float, float]]:
    """The share that is paid fast in each town, with a range."""
    out = {}
    for town in sorted({c.town for c in claims}):
        hits = [float(decide(c) == "fast") for c in claims if c.town == town and only(c)]
        out[town] = (sum(hits) / len(hits), *interval(hits, draws=500))
    return out


def gap(groups: dict[str, tuple[float, float, float]]) -> float:
    rates = [g[0] for g in groups.values()]
    return max(rates) - min(rates)


def report(name: str, decide: Decide, claims: list[Claim]) -> bool:
    print(f"\n{name}")
    swaps = swap_test(decide, claims)
    for what, share in swaps.items():
        print(f"  change only the {what:15} {share:6.1%} of decisions change")
    # Compare honest claims only: people who should all be paid fast.
    groups = by_group(decide, claims, lambda c: not c.needs_check)
    for town, (rate, low, high) in groups.items():
        print(f"  {town:10} paid fast {rate:.0%} ({low:.0%} to {high:.0%})")
    fair = max(swaps.values()) == 0 and gap(groups) <= 0.05
    print(f"  gap between towns {gap(groups):.0%}: {'pass' if fair else 'STOP, and find the reason'}")
    return fair


if __name__ == "__main__":
    people = make_claims()
    results = {"old": report("The old rule", old_rule, people), "new": report("The new rule", new_rule, people)}
    if "--gate" in sys.argv and not results["new"]:
        sys.exit("BLOCKED: the rule treats similar people differently")
