import heapq
import random
import statistics
import sys
from collections.abc import Callable
from dataclasses import dataclass, field

POINTS = {"medical": 6, "unsafe": 4, "children": 2}


@dataclass
class Claim:
    number: int
    arrives: float
    needs: list[str]
    dollars: int
    language: str
    calls: int
    contacted: float = -1
    failures: int = 0


@dataclass
class Result:
    claims: list[Claim]
    to_person: int = 0
    lost: list[int] = field(default_factory=list)


def make(count: int = 1000, seed: int = 12) -> list[Claim]:
    rng = random.Random(seed)
    return [Claim(number=i, arrives=max(0.0, rng.gauss(10, 5)),
                  needs=[n for n, share in (("medical", .06), ("unsafe", .15), ("children", .25)) if rng.random() < share],
                  dollars=int(rng.lognormvariate(9, 1)), language=rng.choices(["English", "Spanish"], [8, 2])[0],
                  calls=rng.choice([0, 0, 1, 3])) for i in range(count)]


def by_need(claim: Claim, now: float) -> float:
    """Our rule: need first. Each hour of waiting adds a little, so that nobody waits for ever."""
    return sum(POINTS[n] for n in claim.needs) + 0.1 * (now - claim.arrives)


def by_arrival(claim: Claim, now: float) -> float:
    return now - claim.arrives


def by_value(claim: Claim, now: float) -> float:
    return claim.dollars


def by_noise(claim: Claim, now: float) -> float:
    return claim.calls * 10 + now - claim.arrives


def replay(claims: list[Claim], rule: Callable[[Claim, float], float], workers: int = 8, minutes: float = 15,
           fail: float = 0.05, seed: int = 1) -> Result:
    """Each worker takes the claim with the highest score. Five percent of tries fail, and go back in the queue."""
    rng, result = random.Random(seed), Result(claims)
    coming = sorted(claims, key=lambda c: c.arrives)
    free = [0.0] * workers
    heapq.heapify(free)
    waiting: list[Claim] = []
    while coming or waiting:
        now = heapq.heappop(free)
        if not waiting:
            now = max(now, coming[0].arrives)
        while coming and coming[0].arrives <= now:
            waiting.append(coming.pop(0))
        claim = max(waiting, key=lambda c: (rule(c, now), -c.number))
        waiting.remove(claim)
        done = now + minutes / 60
        heapq.heappush(free, done)
        if rng.random() < fail:
            claim.failures += 1
            if claim.failures < 3:
                waiting.append(claim)
                continue
            result.to_person += 1
        claim.contacted = done
    result.lost = [c.number for c in claims if c.contacted < 0]
    return result


def wait(claims: list[Claim]) -> tuple[float, float]:
    hours = sorted(c.contacted - c.arrives for c in claims)
    return statistics.median(hours), hours[int(len(hours) * .95) - 1]


GROUPS: dict[str, Callable[[Claim], bool]] = {
    "everyone": lambda c: True, "medical need": lambda c: "medical" in c.needs, "unsafe home": lambda c: "unsafe" in c.needs,
    "no special need": lambda c: not c.needs, "English": lambda c: c.language == "English", "Spanish": lambda c: c.language == "Spanish"}

if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    for rule in (by_arrival, by_value, by_noise, by_need):
        result = replay(make(count), rule)
        print(f"\n{rule.__name__}: lost {len(result.lost)}, passed to a person after 3 failures {result.to_person}")
        for name, belongs in GROUPS.items():
            middle, slow = wait([c for c in result.claims if belongs(c)])
            print(f"   {name:16} median {middle:5.1f} h   95% within {slow:5.1f} h")
