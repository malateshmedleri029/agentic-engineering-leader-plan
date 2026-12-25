import random
import re
import time
from concurrent.futures import ThreadPoolExecutor

from fde_lab.llm import ask, user

rng = random.Random(10)
used = [0]


def say(prompt: str) -> str:
    reply = ask([user(prompt)])
    used[0] += reply.tokens_in + reply.tokens_out
    return reply.text


def numbers(text: str) -> list[int]:
    return [int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", text)]


FILLER = "This policy follows the usual terms. Notices go to the address on file. " * 25


def parallel_case() -> tuple[list[str], list[int]]:
    answers = [rng.randrange(500, 9500, 50) for _ in range(6)]
    return [f"{FILLER} The deductible of policy {i} is {a} dollars. {FILLER}" for i, a in enumerate(answers)], answers


def sequential_case() -> tuple[str, int]:
    damage, limit, share, paid = rng.randrange(20, 90) * 1000, rng.randrange(30, 70) * 1000, rng.choice([2, 5, 10]), 1500
    text = (f"Damage is {damage} dollars. The limit is {limit}. The deductible is {share} percent of the limit. "
            f"We paid {paid} in advance.")
    return text, min(damage, limit) - limit * share // 100 - paid


STEPS = ["Take the smaller of damage and limit.", "Work out the deductible in dollars.", "Subtract the deductible.",
         "Subtract the advance.", "State the final payment."]
ASK = "List the deductible of each policy, in order. Reply only with the numbers, separated by spaces.\n\n"


def parallel(agents: int) -> bool:
    documents, answers = parallel_case()
    size = len(documents) // agents
    groups = [documents[i:i + size] for i in range(0, len(documents), size)]
    with ThreadPoolExecutor(agents) as pool:
        found = pool.map(lambda group: numbers(say(ASK + "\n\n".join(group))), groups)
    return [n for part in found for n in part] == answers


def sequential(agents: int) -> bool:
    text, answer = sequential_case()
    if agents == 1:
        last = say(f"{text}\nDo these steps, and end with the final payment as a number:\n" + "\n".join(STEPS))
    else:
        last = text
        for part in (STEPS[:2], STEPS[2:4], STEPS[4:]):
            last = say(f"A colleague gave you this:\n{last}\n\nDo only this: {' '.join(part)} "
                       "Reply in one or two sentences for the next colleague.")
    return numbers(last)[-1:] == [answer]


print(f"{'task':12}{'agents':>7}{'right':>7}{'tokens':>9}{'seconds':>9}")
for task in (parallel, sequential):
    for agents in (1, 3):
        rng.seed(10)
        used[0], began = 0, time.perf_counter()
        right = sum(task(agents) for _ in range(10))
        print(f"{task.__name__:12}{agents:>7}{right:>6}/10{used[0]:>8}{time.perf_counter() - began:>9.1f}")
