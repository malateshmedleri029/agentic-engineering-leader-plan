import json
import os
from typing import Any

import boto3  # type: ignore[import-untyped]
import psycopg

from fde_lab.chunks import Chunk, read_chunks

DB = os.environ.get("DATABASE_URL", "postgresql://postgres:lab@localhost:5432/postgres")
SIZE = 512
SETUP = f"""
CREATE EXTENSION IF NOT EXISTS vector;
DROP TABLE IF EXISTS chunks;
CREATE TABLE chunks (
  id serial PRIMARY KEY, tenant text NOT NULL, source text NOT NULL, page int NOT NULL,
  heading text NOT NULL, body text NOT NULL, embedding vector({SIZE}) NOT NULL,
  words tsvector GENERATED ALWAYS AS (to_tsvector('english', body)) STORED
);
CREATE INDEX ON chunks USING gin (words);
"""


def embed(text: str, client: Any = None) -> str:
    client = client or boto3.client("bedrock-runtime")
    reply = client.invoke_model(
        modelId="amazon.titan-embed-text-v2:0",
        body=json.dumps({"inputText": text, "dimensions": SIZE, "normalize": True}),
    )
    return json.dumps(json.loads(reply["body"].read())["embedding"])


def load(chunks: list[Chunk], tenant: str, client: Any = None) -> int:
    with psycopg.connect(DB) as db:
        for c in chunks:
            db.execute(
                "INSERT INTO chunks (tenant, source, page, heading, body, embedding) VALUES (%s,%s,%s,%s,%s,%s)",
                (tenant, c.source, c.page, c.heading, c.text, embed(c.text, client)),
            )
    return len(chunks)


def by_meaning(query: str, tenant: str, k: int = 5, client: Any = None) -> list[tuple[int, str, str]]:
    with psycopg.connect(DB) as db:
        return db.execute(
            "SELECT id, source, body FROM chunks WHERE tenant = %s ORDER BY embedding <=> %s::vector LIMIT %s",
            (tenant, embed(query, client), k),
        ).fetchall()


if __name__ == "__main__":
    with psycopg.connect(DB) as db:
        db.execute(SETUP)
    every = read_chunks("data/pdfs")
    shared = [c for c in every if c.source.startswith("guideline")]
    print("north:", load(shared + [c for c in every if c.source[-5] in "12"], "north"))
    print("south:", load(shared + [c for c in every if c.source[-5] in "345"], "south"))
