import json
import random
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from fde_lab.llm import LITE, ask, user
from fde_lab.stats import interval

Case = dict[str, Any]
ANSWER = {"tools": [{"toolSpec": {"name": "answer", "description": "Give your final answer.", "inputSchema": {"json": {
    "type": "object", "required": ["why", "covered"], "properties": {"why": {"type": "string"}, "covered": {"type": "boolean"}}}}}}],
    "toolChoice": {"tool": {"name": "answer"}}}
VIEWS = ["You are an underwriter.", "You are a claims adjuster.", "You are a lawyer. Look for exclusions first.",
         "You are an auditor. Check every date and number.", "You speak for the customer, and you are honest."]


def cases(count: int = 50) -> list[Case]:
    """Code knows the right answer, because it wrote the policy."""
    rng, made = random.Random(50), []
    for i in range(count):
        wait, start, day = rng.choice([14, 30]), rng.randrange(1, 28), rng.randrange(5, 60)
        empty, limit = rng.randrange(0, 80), rng.choice([30, 60])
        endorsed, cause = rng.random() < 0.5, rng.choice(["burst pipe", "sewer backup"])
        right = day >= wait and (empty <= limit) and (cause == "burst pipe" or endorsed)
        made.append({"id": i, "right": right, "text":
            f"Policy: Water damage from a burst pipe is covered. Sewer backup is excluded, unless endorsement W-7 is attached. "
            f"Cover for water starts {wait} days after the policy begins. No water damage is covered if the home was empty for more than "
            f"{limit} days in a row before the loss. Endorsements: {'W-7' if endorsed else 'none'}. The policy began on March {start}.\n"
            f"Loss: a {cause}, {day} days after the policy began. The owners had been away for {empty} days.\nIs this loss covered?"})
    return made


def vote(text: str, view: str = "", heat: float = 0) -> tuple[bool, int]:
    reply = ask([user(text)], model=LITE, system=view, tools=ANSWER, temperature=heat)
    given = reply.calls[0]["input"] if reply.calls else {}
    return bool(given.get("covered")), reply.tokens_in + reply.tokens_out


def one(case: Case) -> tuple[bool, int, list[bool]]:
    answer, tokens = vote(case["text"])
    return answer, tokens, [answer]


def five(case: Case) -> tuple[bool, int, list[bool]]:
    votes = [vote(case["text"], heat=0.7) for _ in range(5)]
    return sum(v for v, _ in votes) >= 3, sum(t for _, t in votes), [v for v, _ in votes]


def views(case: Case) -> tuple[bool, int, list[bool]]:
    votes = [vote(case["text"], view, 0.7) for view in VIEWS]
    return sum(v for v, _ in votes) >= 3, sum(t for _, t in votes), [v for v, _ in votes]


def debate(case: Case) -> tuple[bool, int, list[bool]]:
    said, tokens = "", 0
    for side in ("the loss IS covered", "the loss is NOT covered"):
        reply = ask([user(f"{case['text']}\n\n{said}\nArgue in four sentences that {side}. Quote the policy. Never invent a fact.")])
        said += f"\nArgument that {side}: {reply.text}"
        tokens += reply.tokens_in + reply.tokens_out
    answer, more = vote(f"{case['text']}\n{said}\n\nYou are the judge. Check both arguments against the policy.")
    return answer, tokens + more, [answer]


if __name__ == "__main__":
    chosen, saved = cases(int(sys.argv[1]) if len(sys.argv) > 1 else 50), {}
    for method in (one, five, views, debate):
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(method, chosen))
        right = [float(answer == case["right"]) for (answer, _, _), case in zip(rows, chosen)]
        low, high = interval(right)
        tokens = sum(t for _, t, _ in rows)
        wrong = Counter(sum(v != case["right"] for v in votes) for (_, _, votes), case in zip(rows, chosen) if len(votes) == 5)
        together = f"   all five wrong: {wrong[5]}   split: {sum(wrong[n] for n in (1, 2, 3, 4))}" if wrong else ""
        print(f"{method.__name__:7}{sum(right):3.0f}/{len(chosen)} ({low:.0%} to {high:.0%})   "
              f"{tokens / max(sum(right), 1):6,.0f} tokens per right answer{together}")
        saved[method.__name__] = {"right": sum(right), "of": len(chosen), "tokens": tokens}
    Path("data/vote_or_debate.json").write_text(json.dumps(saved, indent=1))
