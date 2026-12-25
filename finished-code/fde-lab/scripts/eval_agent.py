import sys

from fde_lab.agent import run

CASES = [
    ("What is the deductible in dollars on policy P-100?", ["4,000", "4000"]),
    ("What is the deductible in dollars on policy P-200?", ["1,500", "1500"]),
    ("Who holds policy P-200?", ["Ben Cole"]),
    # Add 12 more, including at least three with no available answer.
]

passed = tokens = 0
for question, accepted in CASES:
    outcome = run(question, log=lambda _: None)
    good = any(text.lower() in outcome["answer"].lower() for text in accepted)
    passed += good
    tokens += outcome["tokens"]
    if not good:
        print("MISS:", question, "->", outcome["answer"])
print(f"{passed}/{len(CASES)} passed, {tokens // len(CASES)} tokens each")
sys.exit(passed < len(CASES))
