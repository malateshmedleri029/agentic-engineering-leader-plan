from collections import defaultdict
from typing import Any

import psycopg

from fde_lab.llm import ask, user
from fde_lab.store import DB, by_meaning

Row = tuple[int, str, str]


def by_words(query: str, tenant: str, k: int = 5) -> list[Row]:
    with psycopg.connect(DB) as db:
        return db.execute(
            """SELECT id, source, body FROM chunks,
                      (SELECT replace(plainto_tsquery('english', %s)::text, '&', '|')::tsquery AS q) AS query
               WHERE tenant = %s AND words @@ q ORDER BY ts_rank_cd(words, q) DESC, id LIMIT %s""",
            (query, tenant, k),
        ).fetchall()


def fuse(*lists: list[Row]) -> list[Row]:
    score: dict[int, float] = defaultdict(float)
    rows: dict[int, Row] = {}
    for found in lists:
        for rank, row in enumerate(found, 1):
            score[row[0]] += 1 / (60 + rank)
            rows[row[0]] = row
    return [rows[i] for i in sorted(score, key=lambda i: -score[i])]


def both(query: str, tenant: str, k: int = 5, client: Any = None) -> list[Row]:
    return fuse(by_words(query, tenant, 20), by_meaning(query, tenant, 20, client))[:k]


RANK: dict[str, Any] = {
    "tools": [{"toolSpec": {
        "name": "rank", "description": "Return the numbers of the passages that best answer the question, best first.",
        "inputSchema": {"json": {"type": "object", "required": ["best"], "properties": {
            "best": {"type": "array", "items": {"type": "integer"}}}}}}}],
    "toolChoice": {"tool": {"name": "rank"}},
}


def reranked(query: str, tenant: str, k: int = 5, client: Any = None) -> list[Row]:
    rows = both(query, tenant, 20, client)
    listing = "\n".join(f"{n}. {row[2]}" for n, row in enumerate(rows))
    reply = ask([user(f"Question: {query}\n\nPassages:\n{listing}")], tools=RANK, client=client)
    best = reply.calls[0]["input"].get("best", []) if reply.calls else []
    order = [n for n in dict.fromkeys(best) if isinstance(n, int) and 0 <= n < len(rows)]
    return [rows[n] for n in [*order, *(n for n in range(len(rows)) if n not in order)]][:k]
