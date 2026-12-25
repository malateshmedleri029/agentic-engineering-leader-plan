from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class Fact(BaseModel):
    name: str
    value: str
    source: str


class Coverage(BaseModel):
    covered: Literal["yes", "no", "unclear"]
    clause: str
    reason: str


class Damage(BaseModel):
    estimate: float
    source: str


Status = Literal["open", "needs_person", "ready_for_adjuster"]
OWNER = {"facts": "intake", "coverage": "coverage", "damage": "damage", "message": "communication",
         "status": "supervisor", "why": "supervisor"}


class ClaimFile(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    claim_id: str
    report: str
    facts: list[Fact] = []
    coverage: Coverage | None = None
    damage: Damage | None = None
    message: str = ""
    status: Status = "open"
    why: list[str] = []
    history: list[str] = []

    def write(self, agent: str, field: str, value: Any) -> None:
        if OWNER.get(field) != agent:
            raise PermissionError(f"{agent} may not write {field}. Its owner is {OWNER.get(field, 'nobody')}.")
        setattr(self, field, value)
        self.history.append(f"{agent} wrote {field}")

    def fact(self, name: str) -> str:
        return next((f.value for f in self.facts if f.name == name), "")
