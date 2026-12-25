import json
import random
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

FILE = "data/shared.db"
AGENTS = ["intake", "coverage", "damage", "communication"]


class Conflict(Exception):
    """Someone else changed the file after you read it."""


def connect(path: str = FILE) -> sqlite3.Connection:
    db = sqlite3.connect(path, timeout=30, isolation_level=None)
    db.execute("CREATE TABLE IF NOT EXISTS files (id TEXT PRIMARY KEY, version INTEGER, body TEXT)")
    return db


def read(db: sqlite3.Connection, claim: str) -> tuple[int, dict[str, Any]]:
    version, body = db.execute("SELECT version, body FROM files WHERE id = ?", (claim,)).fetchone()
    return version, json.loads(body)


def write_blind(db: sqlite3.Connection, claim: str, body: dict[str, Any]) -> None:
    db.execute("UPDATE files SET body = ?, version = version + 1 WHERE id = ?", (json.dumps(body), claim))


def write_checked(db: sqlite3.Connection, claim: str, body: dict[str, Any], seen: int) -> None:
    """One statement checks and writes, so nobody can slip in between."""
    changed = db.execute("UPDATE files SET body = ?, version = version + 1 WHERE id = ? AND version = ?",
                         (json.dumps(body), claim, seen)).rowcount
    if not changed:
        raise Conflict(claim)


def agent(name: str, way: str, path: str, notes: int = 25) -> int:
    """Add notes to the shared file. Returns how often it had to try again."""
    db, retries, rng = connect(path), 0, random.Random(name)
    for i in range(notes):
        claim = f"C-1/{name}" if way == "owned" else "C-1"
        while True:
            version, body = read(db, claim)
            time.sleep(rng.random() / 500)  # the agent thinks
            body["notes"].append(f"{name} {i}")
            try:
                if way == "blind":
                    write_blind(db, claim, body)
                else:
                    write_checked(db, claim, body, version)
                break
            except Conflict:
                retries += 1
                time.sleep(rng.random() / 100)  # wait a different time than the others
    db.close()
    return retries


def trial(way: str, path: str = FILE) -> tuple[int, int]:
    """Four agents at once. Returns the notes that were lost, and the retries."""
    Path(path).unlink(missing_ok=True)
    db = connect(path)
    parts = [f"C-1/{a}" for a in AGENTS] if way == "owned" else ["C-1"]
    db.executemany("INSERT INTO files VALUES (?, 1, ?)", [(p, json.dumps({"notes": []})) for p in parts])
    with ThreadPoolExecutor(4) as pool:
        retries = sum(pool.map(lambda name: agent(name, way, path), AGENTS))
    kept = sum(len(read(db, p)[1]["notes"]) for p in parts)
    db.close()
    return 100 - kept, retries


if __name__ == "__main__":
    for way in sys.argv[1:] or ["blind", "checked", "owned"]:
        lost, retries = trial(way)
        print(f"{way:8} lost {lost:3} of 100 notes   retries {retries}")
