import json
import os
import sqlite3
import sys
from collections.abc import Callable
from typing import Any

Work = Callable[[str], Any]  # gets a key that is the same on every try


class Journal:
    """Remembers each finished step, so that a crashed run can go on."""
    def __init__(self, path: str) -> None:
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS steps (run TEXT, name TEXT, result TEXT, PRIMARY KEY (run, name))")

    def step(self, run: str, name: str, work: Work) -> Any:
        row = self.db.execute("SELECT result FROM steps WHERE run = ? AND name = ?", (run, name)).fetchone()
        if row:
            return json.loads(row[0])
        maybe_crash(f"before {name}")
        result = work(f"{run}/{name}")
        maybe_crash(f"after {name}")  # the worst moment: it is done, and nobody wrote it down
        with self.db:
            self.db.execute("INSERT INTO steps VALUES (?, ?, ?)", (run, name, json.dumps(result)))
        return result

    def done(self, run: str) -> list[str]:
        return [r[0] for r in self.db.execute("SELECT name FROM steps WHERE run = ? ORDER BY rowid", (run,))]


def maybe_crash(where: str) -> None:
    if os.environ.get("CRASH_AT") == where:
        print(f"CRASH {where}", flush=True)
        os._exit(1)  # like a power cut: nothing gets a chance to clean up


class Outside:
    """The world: a bank, a calendar, a mailbox. It ignores a key that it has already seen."""
    def __init__(self, path: str, safe: bool = True) -> None:
        self.db, self.safe = sqlite3.connect(path), safe
        self.db.execute("CREATE TABLE IF NOT EXISTS effects (key TEXT, what TEXT)")

    def do(self, key: str, what: str) -> str:
        with self.db:
            seen = self.db.execute("SELECT 1 FROM effects WHERE key = ?", (key,)).fetchone()
            if not (seen and self.safe):
                self.db.execute("INSERT INTO effects VALUES (?, ?)", (key, what))
        return f"{what}: ok"

    def all(self) -> list[str]:
        return [r[0] for r in self.db.execute("SELECT what FROM effects ORDER BY rowid")]


STEPS = ["book the repairer", "pay the deposit", "order parts", "tell the family"]


def repair(run: str, journal: Journal, world: Outside) -> list[str]:
    for name in STEPS:
        journal.step(run, name, lambda key, name=name: world.do(key, name))  # type: ignore[misc]
    return world.all()


if __name__ == "__main__":
    folder = sys.argv[1]
    print(repair("C-1", Journal(f"{folder}/journal.db"), Outside(f"{folder}/world.db", safe="unsafe" not in sys.argv)))
