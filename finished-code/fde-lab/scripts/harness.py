import json
import sys
from pathlib import Path
from typing import Any

from fde_lab.llm import ask, user
from fde_lab.underwriting import GUIDELINES

FOLDER = Path("data/harness")
PLAN, NOTES, EVIDENCE = FOLDER / "plan.json", FOLDER / "progress.md", FOLDER / "evidence.jsonl"
QUESTIONS = [f"{start} {about}?" for about in ("sprinklers in a warehouse", "a wood-frame building", "a building near a river", "past losses", "a brick office")
             for start in ("What is our rule on", "When do we refer", "When do we decline because of", "What should the broker send us about")]
VERDICT: dict[str, Any] = {"tools": [{"toolSpec": {"name": "verdict", "description": "Your verdict.", "inputSchema": {"json": {
    "type": "object", "required": ["reason", "passed"], "properties": {"reason": {"type": "string"}, "passed": {"type": "boolean"}}}}}}],
    "toolChoice": {"tool": {"name": "verdict"}}}


def begin() -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    PLAN.write_text(json.dumps([{"id": i + 1, "question": q, "state": "open", "tries": 0} for i, q in enumerate(QUESTIONS)], indent=1))
    NOTES.write_text("# Progress notes\nGoal: a short answer page for brokers. 60 words at most for each answer. Name the rule, such as G-12.\n")
    EVIDENCE.write_text("")


def code_check(answer: str) -> str:
    """Free checks come first."""
    if len(answer.split()) > 60:
        return "longer than 60 words"
    rules = {text[:4] for text in GUIDELINES.values()}
    named = {word.strip(".,:;()") for word in answer.split() if word.startswith("G-")}
    return f"names a rule that doesn't exist: {named - rules}" if named - rules else ""


def session(client: Any = None) -> str:
    """One fresh session. All that it knows comes from the three files."""
    plan = json.loads(PLAN.read_text())
    item = next((i for i in plan if i["state"] == "open"), None)
    if item is None:
        return "nothing left"
    rules = "\n".join(GUIDELINES.values())
    answer = ask([user(f"{NOTES.read_text()}\nOur rules:\n{rules}\n\nAnswer this one question for brokers. If our rules don't settle it, say that an "
                       f"underwriter decides.\nQuestion: {item['question']}")], client=client).text.strip()
    problem = code_check(answer)
    if not problem:
        reply = ask([user(f"Rules:\n{rules}\n\nQuestion: {item['question']}\nAnswer: {answer}\n\nYou didn't write this. Does each statement follow from the "
                          "rules, or say that an underwriter decides?")], tools=VERDICT, client=client)
        verdict = reply.calls[0]["input"] if reply.calls else {"passed": False, "reason": "no verdict"}
        problem = "" if verdict["passed"] else str(verdict["reason"])
    item["tries"] += 1
    item["state"] = "done" if not problem else "open" if item["tries"] < 3 else "needs a person"
    with EVIDENCE.open("a") as file:
        file.write(json.dumps({"id": item["id"], "try": item["tries"], "answer": answer, "problem": problem}) + "\n")
    if problem:
        with NOTES.open("a") as file:
            file.write(f"- Item {item['id']}, try {item['tries']} failed: {problem[:150]}\n")
    PLAN.write_text(json.dumps(plan, indent=1))  # last, so that a crash repeats an item and never skips one
    return f"item {item['id']:2} {item['state']}{': ' + problem[:80] if problem else ''}"


if __name__ == "__main__":
    if "new" in sys.argv or not PLAN.exists():
        begin()
    count = next((int(a) for a in sys.argv if a.isdigit()), 1)
    for _ in range(count):
        line = session()
        print(line)
        if line == "nothing left":
            break
    states = [i["state"] for i in json.loads(PLAN.read_text())]
    print({state: states.count(state) for state in sorted(set(states))})
