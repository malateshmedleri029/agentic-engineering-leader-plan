import html
import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse

from fde_lab import register
from fde_lab.audit import Audit

app = FastAPI(title="Agent control tower")


def saved(name: str) -> Any:
    file = Path(f"data/{name}.json")
    return json.loads(file.read_text()) if file.exists() else []


def worries() -> list[str]:
    """The first thing on the page is what needs a decision."""
    out = [f"{a.name}: {gap}" for a in register.load().values() for gap in a.gaps]
    out += [f"{a.name} is stopped" for a in register.load().values() if not a.running]
    out += [f"{g['goal']}: the error budget goes {g['burn']} times too fast" for g in saved("slo") if g["burn"] > 1]
    return out + ([] if Audit().intact() else ["the audit log was changed"])


@app.get("/", response_class=HTMLResponse)
def page() -> str:
    esc = html.escape
    todo = "".join(f"<li>{esc(w)}</li>" for w in worries()) or "<li>Nothing needs you today.</li>"
    agents = "".join(f"<tr><td><b>{esc(a.name)}</b><td>{esc(a.owner) or 'nobody'}<td>{a.tier}<td>${a.dollars_a_month:,.0f}<td>{esc(a.last_eval)}<td>{esc(a.policy) or 'none'}"
                     f"<td><form method=post action='/switch/{esc(a.name)}'><button>{'Stop' if a.running else 'Start'}</button></form></tr>"
                     for a in register.load().values())
    goals = "".join(f"<tr><td>{esc(g['goal'])}<td>{g['target']:.0%}<td>{g['burn']}<td><progress max=2 value={min(g['burn'], 2)}></progress></tr>" for g in saved("slo"))
    costs = "".join(f"<tr><td>{esc(c['step'])}<td>${c['dollars_per_1000']:.2f}<td>{c['right']:.0%}</tr>" for c in saved("cost_steps"))
    return ("<!doctype html><meta charset=utf-8><title>Agent control tower</title><style>body{font:16px/1.5 system-ui;margin:40px;max-width:1000px}td,th{text-align:left;"
            "padding:8px 22px 8px 0;border-bottom:1px solid #ddd}button{font:inherit;padding:6px 14px}</style><h1>Agent control tower</h1>"
            f"<h2>Needs a decision</h2><ul>{todo}</ul><h2>Agents</h2><table><tr><th>Name<th>Owner<th>Risk<th>A month<th>Last test<th>Policy<th></tr>{agents}</table>"
            f"<h2>Promises</h2><table><tr><th>Goal<th>Target<th>Budget use, 1 is on plan<th></tr>{goals}</table>"
            f"<h2>Cost and quality</h2><table><tr><th>Set-up<th>For 1,000 emails<th>Right</tr>{costs}</table>")


@app.post("/switch/{name}")
def switch(name: str) -> RedirectResponse:
    agent = register.load()[name]
    register.switch(name, not agent.running)
    Audit().add(name, "tower user", "stopped" if agent.running else "started", ["control tower"], "stop switch", "done", [])
    return RedirectResponse("/", 303)
