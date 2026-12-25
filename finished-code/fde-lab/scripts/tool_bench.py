import sys
from collections.abc import Callable
from typing import Any

from fde_lab import hub_db
from fde_lab.agent import run
from fde_lab.tools import spec

ME = "ana"
POLICY = {"holder": "holder", "covers": "covers", "limit": "limit_usd", "deductible": "deductible_pct"}
SUBMISSION = {"insured": "insured", "building": "building", "size": "square_feet", "sprinklers": "sprinklers"}


def field(get: Callable[..., Any], column: str) -> Callable[..., dict[str, Any]]:
    def tool(record_id: str) -> dict[str, Any]:
        row = get(record_id, ME)
        if not row:
            raise ValueError("not found")
        return {column: row[column]}
    return tool


def whole(get: Callable[..., Any]) -> Callable[..., dict[str, Any]]:
    def tool(record_id: str) -> dict[str, Any]:
        row = get(record_id, ME)
        if not row:
            raise ValueError("not found. Policies look like P-100, submissions like S-1.")
        return dict(row)
    return tool


def top_claim(building: str, column: str) -> dict[str, Any]:
    return {column: hub_db.similar_claims(building, "", ME)["claims"][0][column]}


narrow: dict[str, Callable[..., Any]] = {}
specs = []
for name, column in POLICY.items():
    narrow[f"get_policy_{name}"] = field(hub_db.policy, column)
    specs.append(spec(f"get_policy_{name}", f"Get the {name} of a policy.", record_id="string"))
for name, column in SUBMISSION.items():
    narrow[f"get_submission_{name}"] = field(hub_db.submission, column)
    specs.append(spec(f"get_submission_{name}", f"Get the {name} of a submission.", record_id="string"))
for column in ("cause", "lesson"):
    narrow[f"get_top_claim_{column}"] = lambda building, column=column: top_claim(building, column)
    specs.append(spec(f"get_top_claim_{column}", f"Get the {column} of the largest past claim for a building type.",
                      building="string"))

wide: dict[str, Callable[..., Any]] = {
    "get_policy": whole(hub_db.policy),
    "get_submission": whole(hub_db.submission),
    "search_claims": lambda building: {"claims": hub_db.similar_claims(building, "", ME)["claims"][:3]},
    "create_task": lambda about, note: {"task_id": hub_db.add_task(ME, about, note)},
}
wide_specs = [
    spec("get_policy", "Get a policy: holder, covers, limit, deductible percent. IDs look like P-100.", record_id="string"),
    spec("get_submission", "Get a submission: insured, building, size, sprinklers. IDs look like S-1.", record_id="string"),
    spec("search_claims", "Largest past claims for a building type, brick or wood, with cause and lesson.", building="string"),
    spec("create_task", "Create a follow-up task about a policy or submission.", about="string", note="string"),
]
TASKS: list[tuple[str, list[str]]] = []
for i in range(1, 5):
    p, s = hub_db.policy(f"P-{i}00", ME), hub_db.submission(f"S-{i}", ME)
    assert p and s
    top = hub_db.similar_claims(s["building"], "", ME)["claims"][0]
    TASKS += [
        (f"Who holds policy P-{i}00, and what percent is the deductible?", [p["holder"], str(p["deductible_pct"])]),
        (f"What does P-{i}00 cover, and up to what limit in dollars?", [p["covers"][1], f"{p['limit_usd']:,}"]),
        (f"Who is insured in S-{i}, and how many square feet is the building?", [s["insured"], f"{s['square_feet']:,}"]),
        (f"What building type is S-{i}, and what caused our largest past claim for that type?", [s["building"], top["cause"]]),
        (f"What did we learn from the largest past claim for buildings like S-{i}?", [top["lesson"].split()[1]]),
    ]

print(f"{'tools':10}{'right':>8}{'calls':>8}{'tokens':>10}")
for label, tools, registry in [("ten", specs, narrow), ("four", wide_specs, wide)]:
    right = calls = tokens = 0
    for question, wanted in TASKS[: int(sys.argv[1]) if len(sys.argv) > 1 else 20]:
        out = run(question, tools={"tools": tools}, registry=registry, log=lambda line: None)
        text = out["answer"].replace(",", "").lower()
        right += all(w.replace(",", "").lower() in text for w in wanted)
        calls += sum("toolUse" in block for m in out["messages"] for block in m["content"])
        tokens += out["tokens"]
    print(f"{label:10}{right:>8}{calls:>8}{tokens:>10}")
