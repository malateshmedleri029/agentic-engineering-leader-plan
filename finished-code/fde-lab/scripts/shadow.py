import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from fde_lab.graders import load_cases
from fde_lab.intake import decide
from fde_lab.llm import LITE, PRO
from fde_lab.router import Meter, read
from fde_lab.stats import compare

HANDBOOK = "Record the facts of a broker's email. Leave out any fact that the email does not state."
STORE = Path("data/stored_traces.jsonl")


def answer(email: str, model: str) -> tuple[str, dict[str, Any]]:
    import boto3
    facts = read(email, model, HANDBOOK, Meter(boto3.client("bedrock-runtime")))
    return decide(facts).route, facts.model_dump(exclude_none=True)


def record(count: int = 200) -> None:
    """What the current version told users. In real life, you take these from your traces."""
    rng, cases = random.Random(16), [c for c in load_cases("all") if c["kind"] != "out of scope"]
    chosen = [cases[i % len(cases)] for i in range(count)]
    rng.shuffle(chosen)
    with ThreadPoolExecutor(4) as pool:
        answers = list(pool.map(lambda c: answer(c["email"], LITE), chosen))
    STORE.write_text("".join(json.dumps({"id": f"{c['id']}/{i}", "case": c["id"], "email": c["email"], "right": c["routes"], "route": route, "facts": facts}) + "\n"
                             for i, (c, (route, facts)) in enumerate(zip(chosen, answers))))
    print(f"stored {count} traces")


def shadow(model: str) -> None:
    """The new version answers the same emails. No user sees it."""
    old = [json.loads(line) for line in STORE.read_text().splitlines()]
    with ThreadPoolExecutor(4) as pool:
        new = list(pool.map(lambda t: answer(t["email"], model), old))
    before = [{"id": t["case"], "ok": t["route"] in t["right"]} for t in old]
    after = [{"id": t["case"], "ok": route in t["right"]} for t, (route, _) in zip(old, new)]
    differ = [(t, route, facts) for t, (route, facts) in zip(old, new) if route != t["route"]]
    mean, low, high = compare(before, after)
    worse = sum(t["route"] in t["right"] and route not in t["right"] for t, route, _ in differ)
    print(f"same answer {len(old) - len(differ)}/{len(old)}   better {sum(t['route'] not in t['right'] and r in t['right'] for t, r, _ in differ)}   worse {worse}")
    print(f"change {mean:+.1%} ({low:+.1%} to {high:+.1%})")
    print("Promote" if low > -0.02 and worse <= 2 else "Stop, and read the differences")
    Path("data/differences.md").write_text("\n".join(
        f"## {t['id']}: {t['route']} -> {route}, right is {' or '.join(t['right'])}\n{t['email']}\n- old facts: {t['facts']}\n- new facts: {facts}\n" for t, route, facts in differ))


def canary(share: float, user: str) -> str:
    """The same user always gets the same version, so that nobody sees it change back and forth."""
    return "new" if random.Random(user).random() < share else "old"


if __name__ == "__main__":
    if sys.argv[1] == "record":
        record(int(sys.argv[2]) if len(sys.argv) > 2 else 200)
    elif sys.argv[1] == "canary":
        users = [f"broker-{i}" for i in range(1000)]
        print(f"{sum(canary(0.05, u) == 'new' for u in users)} of 1000 brokers get the new version. Again: {sum(canary(0.05, u) == 'new' for u in users)}")
    else:
        shadow({"pro": PRO, "lite": LITE}.get(sys.argv[1], sys.argv[1]))
