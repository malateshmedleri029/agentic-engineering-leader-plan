import sys
import time
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from fde_lab.intake import Submission, check_appetite, read_email
from fde_lab.underwriting import find_missing
from fde_lab.uw_agent import Trace


class State(TypedDict, total=False):
    email: str
    submission: Submission
    missing: list[str]
    route: str
    reasons: list[str]


def build(client: Any = None) -> Any:
    def read(state: State) -> State:
        return {"submission": read_email(state["email"], client)}

    def check_facts(state: State) -> State:
        return {"missing": find_missing(state["submission"].model_dump())}

    def appetite(state: State) -> State:
        route, reasons = check_appetite(state["submission"])
        return {"route": route, "reasons": reasons}

    def ask_broker(state: State) -> State:
        return {"route": "ask_broker", "reasons": [f"Missing: {name}" for name in state["missing"]]}

    graph = StateGraph(State)
    graph.add_node("read", read)
    graph.add_node("check_facts", check_facts)
    graph.add_node("appetite", appetite)
    graph.add_node("ask_broker", ask_broker)
    graph.add_edge(START, "read")
    graph.add_edge("read", "check_facts")
    graph.add_conditional_edges("check_facts", lambda s: "ask_broker" if s["missing"] else "appetite", ["ask_broker", "appetite"])
    graph.add_edge("appetite", END)
    graph.add_edge("ask_broker", END)
    return graph.compile()


def triage(email: str, client: Any = None) -> Trace:
    began = time.perf_counter()
    calls: list[dict[str, Any]] = []
    final: State = {}
    for step in build(client).stream({"email": email}):
        for name, change in step.items():
            final |= change
            calls.append({"name": {"read": "record_facts", "appetite": "check_appetite"}.get(name, name), "input": {}})
    if final.get("route") != "ask_broker":
        calls.append({"name": final["route"], "input": {}})
    note = f"{final['route']}: {' '.join(final['reasons'])}"
    return Trace(email=email, calls=calls, note=note, seconds=round(time.perf_counter() - began, 2))


if __name__ == "__main__":
    print(build().get_graph().draw_mermaid())
    print(triage(" ".join(sys.argv[1:]) or "Please quote Oak Mill at 1 Main St, Dayton.").note)
