import json
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
from collections.abc import Callable
from typing import Any

from fde_lab.durable import Journal, Outside

Step = tuple[str, Callable[[str], Any], Callable[[str], Any]]  # name, do, undo


class Refused(Exception):
    """The other company said no. That is a business answer, and not a crash."""


def run_saga(run: str, steps: list[Step], journal: Journal) -> str:
    """Do each step. If one is refused, undo the finished ones in reverse order."""
    finished: list[Step] = []
    for step in steps:
        name, do, _ = step

        def attempt(key: str, do: Callable[[str], Any] = do) -> Any:
            try:
                return {"ok": do(key)}
            except Refused as exc:
                return {"refused": str(exc)}  # written down too, so that a restart gives the same answer

        outcome = journal.step(run, f"do {name}", attempt)
        if "refused" in outcome:
            for old, _, undo in reversed(finished):
                journal.step(run, f"undo {old}", undo)
            return f"undone, because: {outcome['refused']}"
        finished.append(step)
    return "finished"


class Bank:
    """Money moves between accounts, and never appears or disappears."""
    def __init__(self, world: Outside) -> None:
        self.world = world

    def move(self, key: str, source: str, target: str, dollars: int) -> str:
        return self.world.do(key, json.dumps([source, target, dollars]))

    def balances(self) -> dict[str, int]:
        out: dict[str, int] = defaultdict(int)
        for line in self.world.all():
            if line.startswith("["):
                source, target, dollars = json.loads(line)
                out[source] -= dollars
                out[target] += dollars
        return dict(out)


def repair_job(world: Outside, fail: str = "", price: int = 1000) -> list[Step]:
    bank = Bank(world)

    def act(name: str, do: Callable[[str], Any]) -> Callable[[str], Any]:
        def work(key: str) -> Any:
            if name == fail:
                raise Refused(f"{name} was refused")
            return do(key)
        return work

    deposit = price // 5
    return [
        ("reserve", act("reserve", lambda k: world.do(k, "slot reserved")), lambda k: world.do(k, "slot released")),
        ("parts", act("parts", lambda k: world.do(k, "parts ordered")), lambda k: world.do(k, "parts returned")),
        ("deposit", act("deposit", lambda k: bank.move(k, "carrier", "repairer", deposit)),
         lambda k: bank.move(k, "repairer", "carrier", deposit)),
        ("rest", act("rest", lambda k: bank.move(k, "carrier", "repairer", price - deposit)),
         lambda k: bank.move(k, "repairer", "carrier", price - deposit)),
        ("letter", act("letter", lambda k: world.do(k, "letter sent")), lambda k: world.do(k, "apology sent")),  # can't be undone, so it is last
    ]


if __name__ == "__main__":
    if len(sys.argv) > 2:  # one job in its own process, so that it can really crash
        world = Outside(f"{sys.argv[1]}/world.db")
        print(run_saga("J-1", repair_job(world, sys.argv[2]), Journal(f"{sys.argv[1]}/journal.db")))
        print(Bank(world).balances(), world.all())
    else:
        for fail in ["", "reserve", "parts", "deposit", "rest", "letter"]:
            with tempfile.TemporaryDirectory() as folder:
                out = subprocess.run([sys.executable, "-m", "fde_lab.saga", folder, fail], capture_output=True, text=True, check=True).stdout
                print(f"{fail or 'nothing':8} fails -> {out.splitlines()[0]:45} money {out.splitlines()[1].split('}')[0]}}}")
        with tempfile.TemporaryDirectory() as folder:
            command = [sys.executable, "-m", "fde_lab.saga", folder, "letter"]
            crash = subprocess.run(command, env={**os.environ, "CRASH_AT": "after undo rest"}, capture_output=True, text=True, check=False)
            print("\nPower cut in the middle of the undo:", crash.stdout.strip())
            print("Start again:", subprocess.run(command, capture_output=True, text=True, check=True).stdout.splitlines()[0:2])
