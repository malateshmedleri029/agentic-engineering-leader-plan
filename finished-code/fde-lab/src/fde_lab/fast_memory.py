"""Keep only what may be a little old. Share it between copies, and never between customers."""
import hashlib
import os
import random
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Protocol

import redis

# How many seconds each kind of fact may be reused. A kind that is not in this list is always read fresh.
KEEP = {"guideline": 3600, "memory": 300}


class Store(Protocol):
    def get(self, key: str) -> str | None: ...
    def put(self, key: str, value: str, seconds: int) -> None: ...


@dataclass
class OwnStore:
    """Lives inside one program. The other copies of the program can't see it."""
    clock: Callable[[], float] = time.monotonic
    data: dict[str, tuple[float, str]] = field(default_factory=dict)

    def get(self, key: str) -> str | None:
        until, value = self.data.get(key, (-1.0, ""))
        return value if self.clock() < until else None

    def put(self, key: str, value: str, seconds: int) -> None:
        self.data[key] = (self.clock() + seconds, value)


class SharedStore:
    """Valkey or Redis. All copies use it. If it is down, we read from the source and the customer still gets an answer."""
    def __init__(self, url: str) -> None:
        self.db = redis.Redis.from_url(url, socket_timeout=0.05, socket_connect_timeout=0.05, decode_responses=True)

    def get(self, key: str) -> str | None:
        try:
            value = self.db.get(key)
        except redis.RedisError:
            return None
        return value if isinstance(value, str) else None

    def put(self, key: str, value: str, seconds: int) -> None:
        try:
            self.db.set(key, value, ex=seconds)
        except redis.RedisError:
            pass


@dataclass
class Cache:
    store: Store
    hits: int = 0
    reads: int = 0

    def read(self, kind: str, tenant: str, version: str, what: str, source: Callable[[], str]) -> str:
        """The key holds the customer and the version. So nobody sees another's facts, and a new version is found at once."""
        self.reads += 1
        seconds = KEEP.get(kind, 0)
        if not seconds:
            return source()
        key = "fde:" + hashlib.sha256(repr((kind, tenant, version, what)).encode()).hexdigest()
        value = self.store.get(key)
        if value is not None:
            self.hits += 1
            return value
        value = source()
        self.store.put(key, value, seconds)
        return value


def context(notes: str, facts: list[str], turns: list[str], last: int = 4) -> str:
    """What the model reads: notes about the old part of the talk, a few facts, and the last turns in full."""
    return "\n".join([notes, *facts, *turns[-last:]])


# ---- A pretend hour: 600 questions, three copies of the service, two customers. The delays are our guesses. ----
SEARCH, POLICY, RECALL, WRITE, READ = 0.6, 0.2, 0.4, 1.2, 0.2  # seconds. READ is for each 1,000 words.


@dataclass(frozen=True)
class Design:
    name: str
    cache: str = "none"  # none, own, shared or careless
    together: bool = False  # recall memory while the other lookups run
    short: bool = False  # three facts and short notes, and not the whole talk


DESIGNS = [Design("1 keep nothing"), Design("2 a cache in each copy", "own"), Design("3 one shared cache", "shared"),
           Design("4 and recall at the same time", "shared", True), Design("5 and a short memory", "shared", True, True),
           Design("6 careless: keep everything", "careless", True, True)]


def run(design: Design, questions: int = 600) -> dict[str, float]:
    rng, now = random.Random(7), 0.0
    own = [OwnStore(lambda: now) for _ in range(3)]
    copies = [Cache(own[0] if design.cache in ("shared", "careless") else own[i]) for i in range(3)]
    policy_version = {f"P-{n}": 1 for n in range(40)}
    everything: dict[str, str] = {}
    times: list[float] = []
    old = 0
    for i in range(questions):
        now = i * 3600 / questions
        if i % 10 == 9:  # somebody changes a policy every minute
            policy_version[rng.choice(list(policy_version))] += 1
        rules = "v1" if i < questions / 2 else "v2"  # the guidelines change once
        policy, topic, tenant = rng.choice(list(policy_version)), f"topic {rng.randrange(12)}", rng.choice(["north", "south"])
        slow = 4 if rng.random() < 0.05 else 1
        spent = {"guideline": 0.0, "policy": 0.0}

        def fetch(kind: str, seconds: float, value: str, spent: dict[str, float] = spent, slow: int = slow) -> Callable[[], str]:
            def source() -> str:
                spent[kind] = seconds * slow
                return value
            return source

        truth = f"{policy} {policy_version[policy]}"
        copy = copies[rng.randrange(3)]
        if design.cache == "careless":  # no version in the key, and a policy is kept too
            copy.reads += 2
            for kind, key, seconds, value in (("guideline", topic, SEARCH, rules), ("policy", policy, POLICY, truth)):
                if key in everything:
                    copy.hits += 1
                else:
                    everything[key] = fetch(kind, seconds, value)()
            old += everything[topic] != rules or everything[policy] != truth
        elif design.cache == "none":
            copy.reads += 2
            fetch("guideline", SEARCH, rules)()
            fetch("policy", POLICY, truth)()
        else:
            seen = copy.read("guideline", tenant, rules, topic, fetch("guideline", SEARCH, rules))
            old += copy.read("policy", tenant, "", policy, fetch("policy", POLICY, truth)) != truth or seen != rules
        lookups = [*spent.values(), RECALL]
        words = 700 if design.short else rng.randrange(2000, 9000)
        times.append((max(lookups) if design.together else sum(lookups)) + words / 1000 * READ + WRITE)
    times.sort()
    reads = sum(c.reads for c in copies)
    return {"middle": times[len(times) // 2], "slow": times[int(len(times) * 0.95)],
            "reused": 100 * sum(c.hits for c in copies) / reads, "old": old}


def main() -> None:
    print(f"{'design':32}{'middle':>8}{'slowest 5%':>12}{'from cache':>12}{'old answers':>13}")
    for design in DESIGNS:
        r = run(design)
        print(f"{design.name:32}{r['middle']:>6.1f} s{r['slow']:>10.1f} s{r['reused']:>10.0f} %{r['old']:>13.0f}")


def check_shared(url: str) -> None:
    """Two copies of the program, one real cache."""
    first, second = Cache(SharedStore(url)), Cache(SharedStore(url))
    asked: list[str] = []

    def source() -> str:
        asked.append("x")
        time.sleep(0.6)
        return "Sprinklers are needed above 25,000 square feet."

    for name, copy, tenant, version in (("copy 1, first time", first, "north", "v1"), ("copy 2, same question", second, "north", "v1"),
                                        ("copy 2, other customer", second, "south", "v1"), ("copy 1, new guidelines", first, "north", "v2")):
        start = time.perf_counter()
        copy.read("guideline", tenant, version + str(os.getpid()), "sprinklers", source)
        print(f"{name:26}{(time.perf_counter() - start) * 1000:>8.1f} ms")
    print(f"The slow search ran {len(asked)} times for 4 questions.")


if __name__ == "__main__":
    check_shared(sys.argv[2]) if sys.argv[1:2] == ["--shared"] else main()
