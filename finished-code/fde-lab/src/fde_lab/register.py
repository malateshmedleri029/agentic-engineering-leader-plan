import html
import json
import sys
import time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

FILE = Path("data/agents.json")


class Agent(BaseModel):
    name: str
    owner: str
    purpose: str
    data: str
    tools: list[str]
    can_act: bool  # can it change something in the world, such as pay or send?
    personal_data: bool
    dollars_a_month: float
    last_eval: str = "never"
    policy: str = ""
    running: bool = True

    @property
    def tier(self) -> Literal["high", "medium", "low"]:
        return "high" if self.can_act and self.personal_data else "medium" if self.can_act or self.personal_data else "low"

    @property
    def gaps(self) -> list[str]:
        """What a board member would ask about."""
        out = [] if self.owner.strip() else ["no owner"]
        out += ["never tested"] if self.last_eval == "never" else []
        return out + (["acts without a policy"] if self.can_act and not self.policy else [])


def load() -> dict[str, Agent]:
    return {a["name"]: Agent(**a) for a in json.loads(FILE.read_text())} if FILE.exists() else {}


def save(agents: dict[str, Agent]) -> None:
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps([a.model_dump() for a in agents.values()], indent=1))


def may_run(name: str) -> None:
    """Every agent calls this first. An agent that isn't in the register can't start."""
    agent = load().get(name)
    if agent is None:
        raise PermissionError(f"{name} is not in the register")
    if not agent.running:
        raise PermissionError(f"{name} was stopped by a person")


def switch(name: str, running: bool) -> None:
    agents = load()
    agents[name].running = running
    save(agents)


def page() -> str:
    rank = {"high": 0, "medium": 1, "low": 2}
    rows = "".join(f"<tr><td><b>{html.escape(a.name)}</b><br>{html.escape(a.purpose)}</td><td>{html.escape(a.owner) or '<mark>nobody</mark>'}</td>"
                   f"<td>{a.tier}</td><td>{html.escape(', '.join(a.tools))}</td><td>${a.dollars_a_month:,.0f}</td><td>{html.escape(a.last_eval)}</td>"
                   f"<td>{'<mark>' + ', '.join(a.gaps) + '</mark>' if a.gaps else 'none'}</td><td>{'running' if a.running else '<mark>stopped</mark>'}</td></tr>"
                   for a in sorted(load().values(), key=lambda a: (rank[a.tier], a.name)))
    return ("<!doctype html><meta charset=utf-8><title>Agent register</title><style>body{font:16px/1.5 system-ui;margin:40px}td,th{text-align:left;"
            "vertical-align:top;padding:10px 20px 10px 0;border-bottom:1px solid #ddd}mark{background:#ffe3a3}</style>"
            f"<h1>{len(load())} agents, ${sum(a.dollars_a_month for a in load().values()):,.0f} a month</h1><table><tr><th>Agent<th>Owner<th>Risk<th>Tools"
            f"<th>Cost<th>Last test<th>Gaps<th>State</tr>{rows}</table>")


def sample() -> None:
    save({a.name: a for a in [
        Agent(name="intake", owner="", purpose="Reads broker emails", data="submissions", tools=["record_facts"], can_act=False, personal_data=True, dollars_a_month=40),
        Agent(name="claims-team", owner="Lee", purpose="Prepares claim files", data="claims", tools=["policy", "report"], can_act=False, personal_data=True,
              dollars_a_month=120, last_eval="2027-03-06"),
        Agent(name="payer", owner="Kim", purpose="Pays small claims", data="claims, accounts", tools=["pay"], can_act=True, personal_data=True, dollars_a_month=15)]})


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["show"]
    if what == "sample":
        sample()
    elif what in ("stop", "start"):
        began = time.perf_counter()
        switch(rest[0], what == "start")
        try:
            may_run(rest[0])
            print(f"{rest[0]} may run")
        except PermissionError as exc:
            print(f"{exc}, after {(time.perf_counter() - began) * 1000:.0f} ms")
    Path("data/register.html").write_text(page())
    for agent in load().values():
        print(f"{agent.name:14}{agent.tier:8}{'running' if agent.running else 'STOPPED':9}{', '.join(agent.gaps) or 'no gaps'}")
