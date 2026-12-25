import json
import time
from pathlib import Path

from fde_lab.search import both, by_words, reranked
from fde_lab.store import by_meaning

questions = json.loads(Path("data/questions.json").read_text())
print(f"{'method':12}{'first':>8}{'top 5':>8}{'sec each':>10}")
for name, method in [("words", by_words), ("meaning", by_meaning), ("both", both), ("reranked", reranked)]:
    first = top = 0
    began = time.perf_counter()
    for item in questions:
        hits = [source == item["source"] and item["has"] in body for _, source, body in method(item["q"], "north")]
        first += hits[:1] == [True]
        top += any(hits)
    each = (time.perf_counter() - began) / len(questions)
    print(f"{name:12}{first / len(questions):>8.0%}{top / len(questions):>8.0%}{each:>10.2f}")
