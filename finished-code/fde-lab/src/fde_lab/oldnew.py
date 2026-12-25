import importlib
import json
import random
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

Risk = dict[str, Any]
URL = "http://localhost:8200/RATE01"
START: Risk = {"VAL": 1_000_000, "SQF": 10_000, "CON": "B", "LOS": 0, "YRB": 1990, "ZIP": "45402", "OCC": "RTL", "SPK": "N"}


def old(risk: Risk) -> dict[str, Any]:
    reply = httpx.post(URL, json=risk, timeout=10)
    reply.raise_for_status()
    return dict(reply.json())


def probe(**change: Any) -> dict[str, Any]:
    """Change one thing, and see what happens. Every question and answer is kept as evidence."""
    risk = {**START, **change}
    answer = old(risk)
    with Path("data/probes.jsonl").open("a") as file:
        file.write(json.dumps({"change": change, "answer": answer}) + "\n")
    return answer


def random_risks(count: int = 1000, seed: int = 17) -> list[Risk]:
    rng = random.Random(seed)
    return [{"VAL": rng.randrange(50_000, 9_000_000, 1000), "SQF": rng.randrange(800, 60_000), "CON": rng.choice("BSWX"), "LOS": rng.choice([0, 0, 0, 1, 1, 2, 3, 4, 5]),
             "YRB": rng.randrange(1900, 2025), "ZIP": rng.choice(["45402", "33101", "33602", "75201", "10001"]), "OCC": rng.choice(["RTL", "OFF", "RST", "WHS", "VAC"]),
             "SPK": rng.choice("YN")} for _ in range(count)]


def compare(new: Callable[[Risk], dict[str, Any]], risks: list[Risk]) -> tuple[float, list[dict[str, Any]]]:
    """Same decision, and the same price to within one dollar."""
    wrong = []
    with httpx.Client() as http:
        for risk in risks:
            a, b = http.post(URL, json=risk).json(), new(risk)
            if a["RC"] != b["RC"] or abs(a["PRM"] - b["PRM"]) > 1:
                wrong.append({"risk": risk, "old": a, "new": b})
    return 1 - len(wrong) / len(risks), wrong


if __name__ == "__main__":
    if sys.argv[1] == "probe":
        print(probe(**json.loads(sys.argv[2])))
    else:
        recovered = importlib.import_module("fde_lab.recovered")
        share, wrong = compare(recovered.rate, random_risks(seed=int(sys.argv[2]) if len(sys.argv) > 2 else 17))
        print(f"{share:.1%} of 1,000 match")
        for case in wrong[:5]:
            print(case)
