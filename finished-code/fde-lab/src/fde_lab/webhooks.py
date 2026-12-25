import hashlib
import hmac
import json
import os
import sqlite3
from collections.abc import Callable
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request


class Inbox:
    """Webhooks can come twice, late or in the wrong order. This makes all three harmless."""
    def __init__(self, path: str = "data/webhooks.db") -> None:
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS seen (event TEXT PRIMARY KEY)")
        self.db.execute("CREATE TABLE IF NOT EXISTS records (id TEXT PRIMARY KEY, version INTEGER, state TEXT)")

    def take(self, event: str, record: str, version: int, state: str) -> str:
        with self.db:
            if not self.db.execute("INSERT OR IGNORE INTO seen VALUES (?)", (event,)).rowcount:
                return "duplicate, ignored"
            changed = self.db.execute("""INSERT INTO records VALUES (?, ?, ?) ON CONFLICT (id) DO UPDATE
                SET version = excluded.version, state = excluded.state WHERE excluded.version > records.version""", (record, version, state)).rowcount
        return "saved" if changed else "older than what we have, ignored"

    def state(self, record: str) -> str:
        row = self.db.execute("SELECT state FROM records WHERE id = ?", (record,)).fetchone()
        return row[0] if row else ""


def sign(body: bytes) -> str:
    return hmac.new(os.environ["WEBHOOK_SECRET"].encode(), body, hashlib.sha256).hexdigest()


def build(inbox: Inbox, after: Callable[[str], None] = lambda record: None) -> FastAPI:
    app = FastAPI(title="Webhooks")

    @app.post("/hook")
    async def hook(request: Request, x_signature: str = Header("")) -> dict[str, Any]:
        body = await request.body()
        if not hmac.compare_digest(sign(body), x_signature):
            raise HTTPException(401, "wrong signature")
        event = json.loads(body)
        result = inbox.take(event["event"], event["record"], int(event["version"]), event["state"])
        if result == "saved":
            after(event["record"])  # a good place to read the current record from the system that owns it
        return {"result": result}

    return app
