import json
import uuid
from typing import Any

import psycopg
from psycopg.rows import dict_row

from fde_lab.store import DB

SETUP = """
DROP TABLE IF EXISTS hub_people, hub_policies, hub_submissions, hub_claims, hub_tasks, hub_searches;
CREATE TABLE hub_people (person text PRIMARY KEY, team text NOT NULL);
CREATE TABLE hub_policies (id text PRIMARY KEY, team text, holder text, covers text[], limit_usd int, deductible_pct int);
CREATE TABLE hub_submissions (id text PRIMARY KEY, team text, insured text, building text, square_feet int, sprinklers bool);
CREATE TABLE hub_claims (id text PRIMARY KEY, policy_id text, building text, cause text, amount int, lesson text);
CREATE TABLE hub_tasks (id serial PRIMARY KEY, person text, about text, note text);
CREATE TABLE hub_searches (id text PRIMARY KEY, person text, filters jsonb, seen int);
"""
CAUSES = ["water", "fire", "theft", "wind"]
LESSONS = {"water": "Old pipes were not checked.", "fire": "Sprinklers were switched off.",
           "theft": "The rear door had no alarm.", "wind": "Roof bolts were loose."}


def seed() -> None:
    with psycopg.connect(DB) as db:
        db.execute(SETUP)
        db.execute("INSERT INTO hub_people VALUES ('ana', 'north'), ('ben', 'south')")
        for i in range(1, 9):
            team = "north" if i <= 4 else "south"
            db.execute("INSERT INTO hub_policies VALUES (%s,%s,%s,%s,%s,%s)",
                       (f"P-{i}00", team, f"Holder {i}", ["fire", ["water", "theft", "wind"][i % 3]], i * 100_000, 1 + i % 3))
            db.execute("INSERT INTO hub_submissions VALUES (%s,%s,%s,%s,%s,%s)",
                       (f"S-{i}", team, f"Shop {i}", ["brick", "wood"][i % 2], i * 4000, i % 3 != 0))
        for i in range(1, 41):
            cause = CAUSES[i % 4]
            db.execute("INSERT INTO hub_claims VALUES (%s,%s,%s,%s,%s,%s)",
                       (f"C-{i}", f"P-{1 + i % 8}00", ["brick", "wood"][i % 2], cause, i * 1000, LESSONS[cause]))


def one(query: str, *values: Any) -> dict[str, Any] | None:
    with psycopg.connect(DB, row_factory=dict_row) as db:
        return db.execute(query, values).fetchone()  # type: ignore[arg-type]


def team_of(person: str) -> str:
    row = one("SELECT team FROM hub_people WHERE person = %s", person)
    return row["team"] if row else ""


def policy(policy_id: str, person: str) -> dict[str, Any] | None:
    return one("SELECT * FROM hub_policies WHERE id = %s AND team = %s", policy_id, team_of(person))


def submission(submission_id: str, person: str) -> dict[str, Any] | None:
    return one("SELECT * FROM hub_submissions WHERE id = %s AND team = %s", submission_id, team_of(person))


def similar_claims(building: str, cause: str, person: str, handle: str = "", size: int = 5) -> dict[str, Any]:
    """Past claims with nothing that identifies a person. The place you reached is kept in the database."""
    seen = 0
    if handle:
        saved = one("SELECT * FROM hub_searches WHERE id = %s AND person = %s", handle, person)
        if not saved:
            raise ValueError("unknown search handle. Start again without one.")
        building, cause, seen = saved["filters"]["building"], saved["filters"]["cause"], saved["seen"]
    with psycopg.connect(DB, row_factory=dict_row) as db:
        rows = db.execute(
            "SELECT cause, building, amount, lesson FROM hub_claims WHERE building = %s AND (cause = %s OR %s = '')"
            " ORDER BY amount DESC, id LIMIT %s OFFSET %s", (building, cause, cause, size + 1, seen)).fetchall()
        more = ""
        if len(rows) > size:
            more = f"search_{uuid.uuid4().hex[:8]}"
            db.execute("INSERT INTO hub_searches VALUES (%s,%s,%s,%s)",
                       (more, person, json.dumps({"building": building, "cause": cause}), seen + size))
    return {"claims": rows[:size], "next_handle": more}


def add_task(person: str, about: str, note: str) -> int:
    row = one("INSERT INTO hub_tasks (person, about, note) VALUES (%s,%s,%s) RETURNING id", person, about, note)
    assert row
    return int(row["id"])


if __name__ == "__main__":
    seed()
    print("8 policies, 8 submissions, 40 claims")
