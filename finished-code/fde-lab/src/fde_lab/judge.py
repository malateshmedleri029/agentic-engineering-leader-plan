import csv
import sys
from typing import Any

from fde_lab.llm import PRO, ask, user

RUBRIC = {
    "grounded": "Every fact in the note is stated in the email. Fail it if even one fact is not there.",
    "complete": "The note says what should happen next, and gives at least one reason.",
    "clear": "A busy underwriter would understand the note after reading it once.",
}
TOOL: dict[str, Any] = {
    "tools": [{"toolSpec": {
        "name": "verdict", "description": "Give the reason first, then the verdict.",
        "inputSchema": {"json": {"type": "object", "required": ["reason", "passed"], "properties": {
            "reason": {"type": "string"}, "passed": {"type": "boolean"}}}}}}],
    "toolChoice": {"tool": {"name": "verdict"}},
}


def judge(email: str, note: str, criterion: str, client: Any = None) -> tuple[bool, str]:
    prompt = f"<email>{email}</email>\n<note>{note}</note>\n\nJudge the note on one point only.\n{RUBRIC[criterion]}"
    reply = ask([user(prompt)], model=PRO, tools=TOOL, client=client)
    found = reply.calls[0]["input"] if reply.calls else {}
    return found.get("passed") is True, str(found.get("reason", "no answer"))


def kappa(a: list[bool], b: list[bool]) -> float:
    """Agreement beyond chance. 1 is perfect, and 0 is no better than guessing."""
    n = len(a)
    same = sum(x == y for x, y in zip(a, b)) / n
    chance = (sum(a) * sum(b) + (n - sum(a)) * (n - sum(b))) / n**2
    return 1.0 if chance == 1 else (same - chance) / (1 - chance)


if __name__ == "__main__":
    with open("evals/labels.csv", newline="") as file:
        rows = list(csv.DictReader(file))
    for criterion in RUBRIC:
        mine = [row[criterion].strip() == "1" for row in rows]
        both = [judge(row["email"], row["note"], criterion) for row in rows]
        its = [passed for passed, _ in both]
        same = sum(x == y for x, y in zip(mine, its)) / len(rows)
        print(f"{criterion:10} agreement {same:.0%}  kappa {kappa(mine, its):.2f}")
        for row, me, (it, reason) in zip(rows, mine, both):
            if me != it and "-v" in sys.argv:
                print(f"   {row['id']} you: {me}, judge: {it}. {reason}")
