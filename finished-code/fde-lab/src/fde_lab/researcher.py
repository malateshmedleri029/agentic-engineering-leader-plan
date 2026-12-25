import sys
from typing import Any

import psycopg

from fde_lab.agent import run
from fde_lab.search import both
from fde_lab.store import DB
from fde_lab.tools import spec

TOOLS = {"tools": [
    spec("search", "Search guidelines, policies and loss histories. Returns five short passages with their file names.",
         query="string"),
    spec("open_document", "Read every passage of one file. Use it when a search result looks right but incomplete.",
         source="string"),
]}


def research(question: str, tenant: str, max_steps: int = 6, client: Any = None, **options: Any) -> dict[str, Any]:
    def search(query: str) -> dict[str, Any]:
        return {"passages": [f"({source}) {body}" for _, source, body in both(query, tenant, 5, client)]}

    def open_document(source: str) -> dict[str, Any]:
        with psycopg.connect(DB) as db:
            rows = db.execute("SELECT body FROM chunks WHERE tenant = %s AND source = %s ORDER BY id",
                              (tenant, source)).fetchall()
        if not rows:
            raise ValueError(f"no file {source}. Use a file name from a search result.")
        return {"text": [row[0] for row in rows]}

    prompt = f"{question}\nUse only facts from the tools, and name the file for each fact."
    return run(prompt, max_steps=max_steps, tools=TOOLS, client=client,
               registry={"search": search, "open_document": open_document}, **options)


if __name__ == "__main__":
    outcome = research(" ".join(sys.argv[1:]), "north")
    print(outcome["answer"])
    print(f"{outcome['steps']} steps, {outcome['tokens']} tokens")
