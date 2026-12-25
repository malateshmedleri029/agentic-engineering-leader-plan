from pathlib import Path
from typing import Any

from fde_lab.audit import Audit
from fde_lab.network import Network, memo, needs
from fde_lab.team import SAMPLE


class Script:
    """A stand-in for the model. It returns one fixed answer for each kind of question."""

    def __init__(self, **answers: dict[str, Any]) -> None:
        self.answers = {
            "facts": {"facts": [{"name": "name", "value": "Ana Ruiz", "source": "report"}]},
            "coverage": {"covered": "yes", "clause": "We cover sudden water damage from a burst pipe.", "reason": "burst pipe"},
            "damage": {"estimate": 4200, "source": "repair report"}, "check": {"problems": []}} | answers

    def converse(self, **request: Any) -> dict[str, Any]:
        name = request.get("toolConfig", {}).get("toolChoice", {}).get("tool", {}).get("name")
        block = {"toolUse": {"toolUseId": "1", "name": name, "input": self.answers[name]}} if name else {"text": "We have your report."}
        return {"output": {"message": {"role": "assistant", "content": [block]}}, "stopReason": "end_turn",
                "usage": {"inputTokens": 1, "outputTokens": 1}}


def run(tmp_path: Path, **answers: dict[str, Any]) -> Any:
    network = Network(":memory:", Audit(str(tmp_path / "audit.jsonl")))
    return network.handle("C-1", SAMPLE, client=Script(**answers))


def test_a_clean_claim_is_ready(tmp_path: Path) -> None:
    file = run(tmp_path)
    assert file.status == "ready_for_adjuster"
    assert all("[" in line for line in memo(file).split("## Facts")[1].split("## For")[0].splitlines() if line.startswith("- "))


def test_not_covered_goes_to_a_person(tmp_path: Path) -> None:
    file = run(tmp_path, coverage={"covered": "no", "clause": "We do not cover damage from a rising river.", "reason": "river"})
    assert file.status == "needs_person"


def test_an_invented_clause_is_caught(tmp_path: Path) -> None:
    file = run(tmp_path, coverage={"covered": "yes", "clause": "Everything is covered.", "reason": "none"})
    assert file.status == "needs_person" and "clause is not in the policy" in file.why[0]


def test_a_broken_answer_goes_to_a_person(tmp_path: Path) -> None:
    assert run(tmp_path, damage={"estimate": "a lot"}).status == "needs_person"


def test_needs_are_found() -> None:
    assert needs("My baby is here and there is no power.") == ["unsafe", "children"]
