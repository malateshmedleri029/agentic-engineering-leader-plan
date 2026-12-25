import argparse
import json
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from fde_lab import graph_agent, remote, strands_uw, uw_agent
from fde_lab.graders import Case, grade, load_cases
from fde_lab.uw_agent import Trace

Target = Callable[[str], Trace]
TARGETS: dict[str, Target] = {"loop": uw_agent.triage, "graph": graph_agent.triage, "remote": remote.triage, "strands": strands_uw.triage}


def run_case(case: Case, target: Target, repeat: int) -> dict[str, Any]:
    began = time.perf_counter()
    try:
        trace = target(case["email"])
    except Exception as exc:  # noqa: BLE001 - a crash is a failed case, not a failed test run
        trace = Trace(email=case["email"], note=f"CRASH {type(exc).__name__}: {exc}")
    trace.seconds = round(time.perf_counter() - began, 2)
    return {"id": case["id"], "kind": case["kind"], "repeat": repeat, "trace": trace.model_dump(), "route": trace.route}


def regrade(rows: list[dict[str, Any]]) -> None:
    cases = {c["id"]: c for c in load_cases("all")}
    for row in rows:
        row["checks"] = grade(cases[row["id"]], Trace.model_validate(row["trace"]))
        row["ok"] = all(row["checks"].values())


def run_all(cases: list[Case], target: Target, repeats: int = 1) -> list[dict[str, Any]]:
    jobs = [(case, target, r) for case in cases for r in range(repeats)]
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(lambda job: run_case(*job), jobs))
    regrade(rows)
    return rows


def report(rows: list[dict[str, Any]]) -> None:
    print(f"{sum(r['ok'] for r in rows)}/{len(rows)} passed")
    for check in rows[0]["checks"]:
        print(f"  {check:28}{sum(r['checks'][check] for r in rows)}/{len(rows)}")
    for row in rows:
        if not row["ok"]:
            print("  MISS", row["id"], row["kind"], row["route"], [c for c, ok in row["checks"].items() if not ok])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default="loop")
    parser.add_argument("--split", default="open", choices=["open", "held", "all"])
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--ids", default="", help="comma-separated case IDs")
    parser.add_argument("--out", default="evals/runs/latest.json")
    parser.add_argument("--regrade", default="", help="grade a saved file again, without running the agent")
    args = parser.parse_args()
    if args.regrade:
        results = json.loads(Path(args.regrade).read_text())
        regrade(results)
    else:
        wanted = set(filter(None, args.ids.split(",")))
        chosen = [c for c in load_cases("all" if wanted else args.split) if not wanted or c["id"] in wanted]
        results = run_all(chosen, TARGETS[args.target], args.repeats)
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(results, indent=1))
    report(results)
