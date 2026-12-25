import re
import sys
from typing import Any

from pydantic import BaseModel

from fde_lab.llm import ask, user
from fde_lab.search import Row, both

NOT_FOUND = "Not found in the documents."
RULES = (
    "Answer the underwriter's question using only the numbered passages. End every sentence with its source, "
    f"like [12]. If the passages do not contain the answer, reply with exactly: {NOT_FOUND}"
)


class Answer(BaseModel):
    text: str
    cited: list[int]
    problems: list[str]
    sources: dict[int, str]


def check(text: str, rows: list[Row]) -> Answer:
    sources = {number: f"{source}: {body}" for number, source, body in rows}
    cited = [int(n) for n in re.findall(r"\[(\d+)\]", text)]
    problems = [f"source {n} was not retrieved" for n in cited if n not in sources]
    if text.strip() != NOT_FOUND:
        sentences = [s for s in re.split(r"(?<=[.!?\]])\s+(?=[A-Z])", text.strip()) if s]
        problems += [f"no source: {s}" for s in sentences if not re.search(r"\[\d+\]", s)]
    return Answer(text=text.strip(), cited=cited, problems=problems, sources=sources)


def answer(question: str, tenant: str, client: Any = None) -> Answer:
    rows = both(question, tenant, 6, client)
    passages = "\n".join(f"[{number}] ({source}) {body}" for number, source, body in rows)
    reply = ask([user(f"Passages:\n{passages}\n\nQuestion: {question}")], system=RULES, client=client)
    return check(reply.text, rows)


if __name__ == "__main__":
    result = answer(" ".join(sys.argv[1:]), "north")
    print(result.text)
    for number in result.cited:
        print(f"  [{number}] {result.sources.get(number, 'UNKNOWN')}")
    print("problems:", result.problems or "none")
