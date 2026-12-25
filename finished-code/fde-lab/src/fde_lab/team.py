import sys
from typing import Any

from pydantic import BaseModel, ValidationError

from fde_lab.claimfile import ClaimFile, Coverage, Damage, Fact
from fde_lab.llm import ask, user


class Facts(BaseModel):
    facts: list[Fact]


class Check(BaseModel):
    problems: list[str]


class Documents(BaseModel):
    report: str
    policy: str
    repair: str


def fill[T: BaseModel](kind: type[T], prompt: str, client: Any = None) -> T:
    """Ask for one typed answer. Give the model one chance to correct itself."""
    name = kind.__name__.lower()
    tools = {"tools": [{"toolSpec": {"name": name, "description": f"Return the {name}.",
                                     "inputSchema": {"json": kind.model_json_schema()}}}], "toolChoice": {"tool": {"name": name}}}
    error = ""
    for _ in range(2):
        reply = ask([user(prompt + error)], tools=tools, client=client)
        try:
            return kind.model_validate(reply.calls[0]["input"] if reply.calls else {})
        except ValidationError as exc:
            error = f"\n\nYour last answer was not valid: {exc.errors()[0]['msg']} at {exc.errors()[0]['loc']}. Try again."
    raise ValueError(f"no valid {name} after two tries")


def rule_problems(file: ClaimFile, docs: Documents) -> list[str]:
    """Checks that need no model. They are free, and never have a bad day."""
    found = []
    if file.coverage and file.coverage.clause not in docs.policy:
        found.append("the quoted clause is not in the policy")
    if file.damage and f"{file.damage.estimate:.0f}" not in docs.repair.replace(",", ""):
        found.append("the estimate is not in the repair report")
    found += [f"the fact '{f.name}' is not in the report" for f in file.facts if f.value.lower() not in docs.report.lower()]
    return found


def process(claim_id: str, docs: Documents, client: Any = None) -> ClaimFile:
    file = ClaimFile(claim_id=claim_id, report=docs.report)
    why: list[str] = []
    try:
        file.write("intake", "facts", fill(Facts, "List the facts of this loss report: name, date, cause, needs, contact wishes. "
                   f"Copy each value exactly as written. Source is report.\n\n{docs.report}", client).facts)
        known = "; ".join(f"{f.name}: {f.value}" for f in file.facts)
        file.write("coverage", "coverage", fill(Coverage, "Is this loss covered? Copy the one clause that decides it, word for word. "
                   f"If the policy doesn't settle it, answer unclear.\n\nFacts: {known}\n\nPolicy: {docs.policy}", client))
        file.write("damage", "damage", fill(Damage, "Give the total repair estimate in dollars, and name its source.\n\n"
                   f"Repair report: {docs.repair}", client))
        why += rule_problems(file, docs)
        view = file.model_dump_json(include={"facts", "coverage", "damage"})
        why += fill(Check, "You are an independent checker. Compare the file with the documents. List each statement that a document "
                    f"does not support. An empty list means that all is well.\n\nFile: {view}\n\nDocuments: {docs.model_dump_json()}",
                    client).problems
        file.write("communication", "message", ask([user(
            "Write three kind, plain sentences to the customer: we have the report, what happens next, and that a person will decide. "
            f"Promise no payment and no date.\n\nFacts: {known}")], client=client).text)
    except ValueError as exc:
        why.append(str(exc))
    if file.coverage is None or file.coverage.covered != "yes":
        why.append("cover is not a clear yes, so an adjuster must decide")
    file.write("supervisor", "why", why or ["every check passed"])
    file.write("supervisor", "status", "needs_person" if why else "ready_for_adjuster")
    return file


SAMPLE = Documents(
    report="Ana Ruiz called on March 15. A burst pipe flooded her basement. She uses an oxygen machine. Text only, please.",
    policy="We cover sudden water damage from a burst pipe. We do not cover damage from a rising river. The deductible is 1000 dollars.",
    repair="Dry the basement, 1200 dollars. New water heater, 3000 dollars. Total: 4200 dollars.")

if __name__ == "__main__":
    sample = SAMPLE.model_copy(update={"repair": SAMPLE.repair.replace("Total: 4200", "Total: 42000")}) if "bad" in sys.argv else SAMPLE
    print(process("C-1", sample).model_dump_json(indent=2))
