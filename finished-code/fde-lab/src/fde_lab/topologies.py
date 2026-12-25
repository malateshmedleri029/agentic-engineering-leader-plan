import random
import re
from typing import Any

from pydantic import BaseModel
from strands import Agent, tool
from strands.models import BedrockModel
from strands.multiagent import Swarm

from fde_lab.llm import LITE


class Case(BaseModel):
    number: int
    cause: str
    covers: list[str]
    deductible: int
    estimate: int

    @property
    def answer(self) -> str:
        return f"PAY {self.estimate - self.deductible}" if self.cause in self.covers else "REFER"


def make_cases(count: int = 20) -> list[Case]:
    rng = random.Random(3)
    return [Case(number=i, cause=rng.choice(["flood", "fire", "theft"]), covers=rng.choice([["flood", "fire"], ["fire", "theft"]]),
                 deductible=rng.choice([500, 1000, 2000]), estimate=rng.randrange(30, 200) * 100) for i in range(count)]


def tools_for(case: Case, broken: bool = False) -> tuple[Any, Any, Any]:
    @tool
    def read_policy() -> dict[str, Any]:
        """Read what this policy covers, and its deductible in dollars."""
        return {"covers": case.covers, "deductible": case.deductible}

    @tool
    def estimate_repair() -> dict[str, Any]:
        """Get the repair estimate in dollars."""
        return {"estimate": case.estimate * 10 if broken else case.estimate}

    @tool
    def read_repair_report() -> str:
        """Read the repairer's original report. Use it to check an estimate."""
        return f"Cause: {case.cause}. Total for all repairs: {case.estimate} dollars."

    return read_policy, estimate_repair, read_repair_report


FORMAT = "End your last message with one line: PAY <dollars>, or REFER if the cause is not covered. Pay is the estimate minus the deductible."


def make(name: str, prompt: str, tools: list[Any], model: Any = None) -> Agent:
    return Agent(name=name, description=prompt.split(".")[0], system_prompt=prompt, tools=tools, callback_handler=None,
                 model=model or BedrockModel(model_id=LITE, temperature=0))


def supervisor(case: Case, broken: bool = False, model: Any = None) -> tuple[str, int]:
    policy, estimate, report = tools_for(case, broken)
    coverage = make("coverage", "You check cover. State what is covered, and the deductible.", [policy], model)
    damage = make("damage", "You estimate damage. State the estimate in dollars.", [estimate], model)
    boss = make("supervisor", "You lead a claim. Ask coverage and damage. Then check the damage estimate against the "
                f"repairer's report yourself, and use the report if they differ. {FORMAT}",
                [coverage.as_tool(), damage.as_tool(), report], model)
    result = boss(f"Claim {case.number}: a {case.cause} loss.", limits={"turns": 12})
    usage = sum(a.event_loop_metrics.accumulated_usage["totalTokens"] for a in (boss, coverage, damage))
    return str(result), usage


def peers(case: Case, broken: bool = False, model: Any = None) -> tuple[str, int]:
    policy, estimate, report = tools_for(case, broken)
    team = [
        make("coverage", "You check cover first. State the covers and the deductible, then hand over to damage.", [policy], model),
        make("damage", "You estimate damage. State the estimate, then hand over to decision with every fact so far.", [estimate], model),
        make("decision", f"You decide on the claim from what your colleagues found. {FORMAT}", [report], model),
    ]
    result = Swarm(team, entry_point=team[0], max_handoffs=6, max_iterations=8)(f"Claim {case.number}: a {case.cause} loss.")
    last = result.node_history[-1].node_id if result.node_history else ""
    return str(result.results[last].result) if last else "", result.accumulated_usage["totalTokens"]


def verdict(text: str) -> str:
    found = re.findall(r"PAY\s*\$?([\d,]+)|(REFER)", text)
    return "" if not found else "REFER" if found[-1][1] else f"PAY {found[-1][0].replace(',', '')}"
