// Guided labs for weeks 1 to 4. Each: min (minutes), have (what you need), t: tasks [title, instruction, code, what you should see], quiz [question, options, index of the right one, why].
// Code that starts with "# file: path" is a file to create. Other code is typed in a terminal, from the fde-lab folder.
const R=(s,...v)=>String.raw(s,...v).replaceAll("@@{","$"+"{"); // write @@{ for a literal ${
const LABS={
w01d1:{min:50,have:"The ten steps on the Set up page, done once. No AWS account yet.",t:[
["Install uv and create the project","Run these in your learn folder from the Set up page. The last line opens the project in VS Code, so leave it out if you work only in Claude Code. Use this folder for every lab until the AgentCore lessons.",R`uv init --package fde-lab
cd fde-lab
uv add --dev ruff mypy pytest
mkdir -p tests data papers
code .`,"A folder with pyproject.toml, uv.lock and src/fde_lab."],
["Write three cleaning functions","Create this file. Read each line, then close it and try to write one function from memory.",R`# file: src/fde_lab/clean.py
from datetime import date, datetime


def clean_name(raw: str) -> str:
    """Collapse spaces and use title case."""
    return " ".join(raw.split()).title()


def parse_amount(raw: str) -> float:
    """Turn '$12,500.50' into 12500.5. Reject negatives."""
    value = float(raw.replace("$", "").replace(",", "").strip())
    if value < 0:
        raise ValueError(f"amount cannot be negative: {raw}")
    return value


def parse_date(raw: str) -> date:
    """Accept 2026-12-28 or 12/28/2026."""
    for pattern in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw.strip(), pattern).date()
        except ValueError:
            continue
    raise ValueError(f"unknown date format: {raw}")`,""],
["Write the first tests","A test calls your function and states what must be true.",R`# file: tests/test_clean.py
from datetime import date

import pytest

from fde_lab.clean import clean_name, parse_amount, parse_date


def test_name() -> None:
    assert clean_name("  ana   RUIZ ") == "Ana Ruiz"


def test_amount() -> None:
    assert parse_amount("$12,500.50") == 12500.5


def test_negative_amount_is_rejected() -> None:
    with pytest.raises(ValueError):
        parse_amount("-5")


def test_both_date_formats() -> None:
    assert parse_date("12/28/2026") == parse_date("2026-12-28") == date(2026, 12, 28)`,""],
["Run all three checks","Tests check behavior, mypy checks types, ruff checks style.",R`uv run pytest -q
uv run mypy src
uv run ruff check .`,"4 passed, no type issues, and all checks passed."],
["Save your work","Commit, then prove that a clean copy works.",R`git add -A
git commit -m "Clean raw claim fields"
git clone . /tmp/fde-check
cd /tmp/fde-check && uv run pytest -q; cd -`,"The clean copy also shows 4 passed."]],
quiz:["Why commit uv.lock?",["It fixes exact package versions, so others get the same result","It makes the code run faster","It hides private packages"],0,"The lock file records every exact version, which makes your result repeatable."]},
w01d2:{min:50,have:"Yesterday's fde-lab project.",t:[
["Add Pydantic","Pydantic checks data when it enters your program.",R`uv add pydantic`,""],
["Describe a claim","Each field has a type and a rule. Anything else is refused.",R`# file: src/fde_lab/models.py
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Policyholder(BaseModel):
    name: str = Field(min_length=2)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Coverage(BaseModel):
    kind: Literal["flood", "fire", "wind", "theft"]
    limit: float = Field(gt=0)
    deductible: float = Field(ge=0)


class Claim(BaseModel):
    claim_id: str = Field(pattern=r"^C-\d{4}$")
    policyholder: Policyholder
    coverage: Coverage
    loss_date: date
    amount: float = Field(gt=0)
    description: str = Field(min_length=5)

    @field_validator("loss_date")
    @classmethod
    def not_in_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("loss date is in the future")
        return value`,""],
["Make 20 test records, five of them broken","Synthetic data lets you practice safely. Never use real customer data here.",R`# file: scripts/make_data.py
import json
from pathlib import Path
from typing import Any


def make(i: int) -> dict[str, Any]:
    kinds = ["flood", "fire", "wind", "theft"]
    return {
        "claim_id": f"C-{1000 + i}",
        "policyholder": {"name": f"Person {i}", "email": f"person{i}@example.com"},
        "coverage": {"kind": kinds[i % 4], "limit": 100000, "deductible": 1000},
        "loss_date": f"2026-0{1 + i % 9}-15",
        "amount": 2500 + 100 * i,
        "description": f"Synthetic loss number {i}",
    }


rows = [make(i) for i in range(20)]
rows[3]["amount"] = -50
rows[7]["policyholder"]["email"] = "not-an-email"
rows[11]["loss_date"] = "2099-01-01"
rows[14]["coverage"]["kind"] = "alien"
del rows[18]["description"]
Path("data").mkdir(exist_ok=True)
Path("data/claims.json").write_text(json.dumps(rows, indent=2))
print(f"wrote {len(rows)} records")`,""],
["Load and report every error","A good loader keeps going and tells you exactly what is wrong.",R`# file: src/fde_lab/loader.py
import json
from pathlib import Path

from pydantic import ValidationError

from fde_lab.models import Claim


def load_claims(path: str) -> tuple[list[Claim], list[str]]:
    good: list[Claim] = []
    errors: list[str] = []
    for row in json.loads(Path(path).read_text()):
        try:
            good.append(Claim.model_validate(row))
        except ValidationError as exc:
            for item in exc.errors():
                field = ".".join(str(part) for part in item["loc"])
                errors.append(f"{row.get('claim_id', '?')} {field}: {item['msg']}")
    return good, errors


if __name__ == "__main__":
    claims, problems = load_claims("data/claims.json")
    print(f"{len(claims)} good, {len(problems)} problems")
    print("\n".join(problems))`,""],
["Run it",  "Read each message as if you were the person who must fix the record.",R`uv run python scripts/make_data.py
uv run python -m fde_lab.loader
git add -A && git commit -m "Validate claims at the boundary"`,"15 good, 5 problems, each with a claim ID and field name."]],
quiz:["A record has a bad email. Where should it be rejected?",["At the edge, when it enters","Inside each function that uses it","In the final report"],0,"Check once at the boundary, and the rest of the program can trust its data."]},
w01d3:{min:45,have:"The loader from yesterday.",t:[
["Create a reusable good record","A fixture gives each test a fresh copy, so tests can't affect each other.",R`# file: tests/conftest.py
from typing import Any

import pytest


@pytest.fixture
def row() -> dict[str, Any]:
    return {
        "claim_id": "C-1001",
        "policyholder": {"name": "Ana Ruiz", "email": "ana@example.com"},
        "coverage": {"kind": "flood", "limit": 100000, "deductible": 1000},
        "loss_date": "2026-03-15",
        "amount": 2500,
        "description": "Water in basement",
    }`,""],
["Test many bad values in one test","Parametrize runs the same test with different inputs.",R`# file: tests/test_loader.py
import json
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from fde_lab.loader import load_claims
from fde_lab.models import Claim


def test_good_row(row: dict[str, Any]) -> None:
    assert Claim.model_validate(row).coverage.kind == "flood"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("claim_id", "1001"),
        ("claim_id", ""),
        ("loss_date", "2099-01-01"),
        ("loss_date", "2026-02-30"),
        ("amount", 0),
        ("amount", -1),
        ("amount", "lots"),
        ("description", "wet"),
    ],
)
def test_bad_values(row: dict[str, Any], field: str, value: Any) -> None:
    row[field] = value
    with pytest.raises(ValidationError):
        Claim.model_validate(row)


def test_missing_field(row: dict[str, Any]) -> None:
    del row["amount"]
    with pytest.raises(ValidationError):
        Claim.model_validate(row)


def test_loader_keeps_going(row: dict[str, Any], tmp_path: Path) -> None:
    file = tmp_path / "claims.json"
    file.write_text(json.dumps([row, {**row, "amount": -1}, row]))
    good, errors = load_claims(str(file))
    assert len(good) == 2
    assert errors == ["C-1001 amount: Input should be greater than 0"]`,""],
["Run the tests","-v names each case.",R`uv run pytest -v`,"15 passed."],
["Break the code on purpose","In models.py, change amount from gt=0 to ge=0 and run again. A test must fail. Then change it back.",R`uv run pytest -q`,"With the bug: 2 failed, 13 passed. After the fix: 15 passed."],
["Commit","",R`git add -A && git commit -m "Test the loader at its boundaries"`,""]],
quiz:["Which test is most likely to find a real bug?",["A typical claim of $2,500","A claim of exactly $0","The same claim twice"],1,"Bugs gather at boundaries, such as zero, empty and the last day of a month."]},
w01d4:{min:50,have:"The fde-lab project.",t:[
["Add the web packages","httpx makes web calls. FastAPI and uvicorn run a small server.",R`uv add httpx fastapi uvicorn`,""],
["Build a slow pretend vendor","Each request takes half a second, like many real systems.",R`# file: scripts/slow_vendor.py
import asyncio

from fastapi import FastAPI

app = FastAPI()


@app.get("/price/{item}")
async def price(item: int) -> dict[str, int]:
    await asyncio.sleep(0.5)
    return {"item": item, "price": item * 10}`,""],
["Fetch with a limit, a timeout and retries","The semaphore lets only a few calls run at once.",R`# file: src/fde_lab/fetch.py
import asyncio
import sys
import time

import httpx


async def fetch_one(client: httpx.AsyncClient, gate: asyncio.Semaphore, item: int) -> int:
    async with gate:
        for attempt in range(3):
            try:
                reply = await client.get(f"/price/{item}", timeout=2)
                reply.raise_for_status()
                return int(reply.json()["price"])
            except httpx.HTTPError:
                if attempt == 2:
                    raise
                await asyncio.sleep(0.2 * 2**attempt)
    raise RuntimeError("unreachable")


async def fetch_all(base: str, count: int, limit: int) -> list[int]:
    gate = asyncio.Semaphore(limit)
    async with httpx.AsyncClient(base_url=base) as client:
        return await asyncio.gather(*(fetch_one(client, gate, i) for i in range(count)))


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    began = time.perf_counter()
    prices = asyncio.run(fetch_all("http://127.0.0.1:8001", 50, limit))
    print(f"limit {limit}: {len(prices)} prices in {time.perf_counter() - began:.1f}s")`,""],
["Start the vendor","Leave this running, and open a second terminal for the next task.",R`uv run uvicorn scripts.slow_vendor:app --port 8001`,"Uvicorn running on http://127.0.0.1:8001"],
["Predict, then measure","Write your prediction first: 50 calls, 0.5 seconds each, limits of 1, 5 and 25.",R`uv run python -m fde_lab.fetch 1
uv run python -m fde_lab.fetch 5
uv run python -m fde_lab.fetch 25`,"About 25 s, 5 s and 1 s. Commit your work when done."]],
quiz:["Async made this about five times faster at a limit of five. Why?",["Waiting overlapped","The computer calculated faster","The vendor replied faster"],0,"Each call still takes half a second. The waits simply overlap."]},
w01d5:{min:50,have:"The Claim model from day 2.",t:[
["Write the API","FastAPI uses your model to check requests automatically.",R`# file: src/fde_lab/api.py
from fastapi import FastAPI, HTTPException

from fde_lab.models import Claim

app = FastAPI(title="Claims desk")
store: dict[str, Claim] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/claims", status_code=201)
def create(claim: Claim) -> dict[str, str]:
    if claim.claim_id in store and store[claim.claim_id] != claim:
        raise HTTPException(409, "claim ID already used with different data")
    store[claim.claim_id] = claim
    return {"claim_id": claim.claim_id, "status": "received"}


@app.get("/claims/{claim_id}")
def read(claim_id: str) -> Claim:
    if claim_id not in store:
        raise HTTPException(404, "claim not found")
    return store[claim_id]`,""],
["Test the promises","The second test proves that sending twice is safe.",R`# file: tests/test_api.py
from typing import Any

from fastapi.testclient import TestClient

from fde_lab.api import app

client = TestClient(app)


def test_health() -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_same_claim_twice_is_safe(row: dict[str, Any]) -> None:
    assert client.post("/claims", json=row).status_code == 201
    assert client.post("/claims", json=row).status_code == 201


def test_conflict(row: dict[str, Any]) -> None:
    client.post("/claims", json=row)
    assert client.post("/claims", json={**row, "amount": 9}).status_code == 409


def test_bad_claim_explains_itself(row: dict[str, Any]) -> None:
    reply = client.post("/claims", json={**row, "amount": -1})
    assert reply.status_code == 422
    assert "amount" in reply.text


def test_unknown_claim() -> None:
    assert client.get("/claims/C-9999").status_code == 404`,""],
["Run the tests","",R`uv run pytest -q`,"20 passed."],
["Use it yourself","Start the server, then open http://127.0.0.1:8000/docs. Send a good claim and a bad one from that page.",R`uv run uvicorn fde_lab.api:app --port 8000`,"An interactive page. The bad claim returns 422 and names the field."],
["Commit","Stop the server with Ctrl+C.",R`git add -A && git commit -m "Serve the claims API"`,""]],
quiz:["A caller sends an amount of -1. Which status fits?",["200, with a note","422, naming the field","500"],1,"4xx tells callers that they must change something, and the message says what."]},
w01d6:{min:90,have:"Docker Desktop or another Docker engine.",t:[
["Write the Dockerfile","Dependencies come before your code, so that code changes don't reinstall everything.",R`# file: Dockerfile
FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev
EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "fde_lab.api:app", "--host", "0.0.0.0", "--port", "8000"]`,""],
["Keep the image clean","",R`# file: .dockerignore
.venv
.git
data
papers
tests
__pycache__`,""],
["Build and run","",R`docker build -t claims-desk:0.1 .
docker run --rm -p 8000:8000 claims-desk:0.1`,"In another terminal, curl localhost:8000/health returns ok."],
["Write a README for a stranger","Cover four things: what it does, how to run it, how to test it, and one limit. Ask someone to follow it without your help.","",""],
["Tag the release","",R`git add -A && git commit -m "Package claims API v0.1"
git tag v0.1`,"git tag lists v0.1."],
["Start your invention log","Create a private file outside this repo. Add today's date, one problem you noticed, and any idea of your own for solving it.","",""]]},
w01d7:{min:60,have:"The ReAct paper, linked above.",t:[
["Predict","Read only the title and abstract. Write what you think acting adds to reasoning.","",""],
["Read the figures","Find the example that compares reasoning only, acting only, and both together.","",""],
["Write five sentences","Claim, method, evidence, weakness, and use to you. Save them.",R`# file: papers/react.md
# ReAct
- Claim:
- Method:
- Evidence:
- Weakness:
- Use to me:`,""],
["Leadership page","Write one page on this week's leadership theme.","",""]]},
w02d1:{min:75,have:"A credit card for AWS sign-up, and a phone for MFA. Today's calls should cost cents.",t:[
["Open and protect your AWS account","Sign up at aws.amazon.com with a personal email. Turn on MFA for the root user. In IAM, create a user called learner with console access, AdministratorAccess and its own MFA. Sign out of root, and use learner from now on.","","The console shows learner at the top right."],
["Set a budget before anything else","In the console, open Billing and Cost Management, then Budgets. Create a monthly cost budget of $25, with email alerts at 50, 90 and 100 percent. Alerts warn you; they do not stop spending.","","Your budget is in the list."],
["Sign in from the terminal","You need AWS CLI 2.32 or newer. This gives you short-lived credentials, with no keys to leak.",R`aws --version
aws login
aws configure set region us-east-1
aws sts get-caller-identity
uv add "boto3[crt]"`,"An ARN that ends in user/learner, and not root."],
["Write one door to every model","All later labs use this file. The Converse API looks the same for every model.",R`# file: src/fde_lab/llm.py
import os
import time
from dataclasses import dataclass, field
from typing import Any

import boto3  # type: ignore[import-untyped]

LITE = os.environ.get("MODEL_LITE", "us.amazon.nova-2-lite-v1:0")
PRO = os.environ.get("MODEL_PRO", "us.amazon.nova-pro-v1:0")


@dataclass
class Reply:
    message: dict[str, Any]
    stop: str
    tokens_in: int
    tokens_out: int
    ms: int
    calls: list[dict[str, Any]] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "".join(b["text"] for b in self.message["content"] if "text" in b)


def ask(messages: list[dict[str, Any]], model: str = LITE, system: str = "",
        tools: dict[str, Any] | None = None, client: Any = None) -> Reply:
    client = client or boto3.client("bedrock-runtime")
    request: dict[str, Any] = {
        "modelId": model,
        "messages": messages,
        "inferenceConfig": {"temperature": 0, "maxTokens": 1000},
    }
    if system:
        request["system"] = [{"text": system}]
    if tools:
        request["toolConfig"] = tools
    began = time.perf_counter()
    out = client.converse(**request)
    message = out["output"]["message"]
    return Reply(
        message=message,
        stop=out["stopReason"],
        tokens_in=out["usage"]["inputTokens"],
        tokens_out=out["usage"]["outputTokens"],
        ms=round((time.perf_counter() - began) * 1000),
        calls=[b["toolUse"] for b in message["content"] if "toolUse" in b],
    )


def user(text: str) -> dict[str, Any]:
    return {"role": "user", "content": [{"text": text}]}`,""],
["Compare two models","Look up today's price per million tokens on the Bedrock pricing page, and type them in place of the zeros.",R`# file: scripts/compare.py
from fde_lab.llm import LITE, PRO, ask, user

# Dollars per million tokens (input, output). Fill these in from the Bedrock pricing page.
PRICE = {LITE: (0.0, 0.0), PRO: (0.0, 0.0)}
QUESTION = "In two sentences, explain an insurance deductible to a teenager."

print(f"{'model':32}{'in':>6}{'out':>6}{'ms':>7}{'cost $':>12}")
for model, (price_in, price_out) in PRICE.items():
    reply = ask([user(QUESTION)], model=model)
    cost = (reply.tokens_in * price_in + reply.tokens_out * price_out) / 1_000_000
    print(f"{model:32}{reply.tokens_in:>6}{reply.tokens_out:>6}{reply.ms:>7}{cost:>12.6f}")
    print("  " + reply.text.replace("\n", " "))`,""],
["Run it","",R`uv run python scripts/compare.py
git add -A && git commit -m "Compare two models"`,"A two-row table and two answers. If a model is refused, open Model catalog in the Bedrock console to check access in your region."]],
quiz:["Temperature 0 makes answers...",["more repeatable","more truthful","cheaper"],0,"Temperature controls randomness. A repeatable answer can still be wrong."]},
w02d2:{min:55,have:"Yesterday's llm.py and AWS sign-in. Run aws login again if it has expired.",t:[
["Create test emails with known answers","The expected values are your answer key. Copy the pattern to make ten.",R`# file: scripts/make_emails.py
import json
from pathlib import Path

seeds = [
    ("C-2001", "Ana Ruiz", "ana@example.com", "flood", "2026-03-15", 4200, "My basement flooded"),
    ("C-2002", "Ben Cole", "ben@example.com", "fire", "2026-05-02", 18500, "A kitchen fire burned the cabinets"),
    ("C-2003", "Chi Tran", "chi@example.com", "wind", "2026-06-20", 7300, "Wind tore shingles off the roof"),
    ("C-2004", "Dee Park", "dee@example.com", "theft", "2026-01-09", 950, "Someone stole my bicycle"),
    ("C-2005", "Eli Stone", "eli@example.com", "flood", "2026-04-11", 12000, "The river came into the garage"),
]
styles = [
    "Hi, I'm {n} ({e}). {d} on {t}. Claim {i}. I think it costs about {a} dollars.",
    "Ref {i}\nName: {n}\nEmail: {e}\nDate of loss: {t}\nEstimate: {a} dollars\n{d}. Please help.",
]
rows = []
for number, seed in enumerate(seeds):
    i, n, e, kind, t, a, d = seed
    for style in styles:
        rows.append({
            "email": style.format(i=i, n=n, e=e, t=t, a=a, d=d),
            "expect": {"claim_id": i, "name": n, "email": e, "kind": kind, "loss_date": t, "amount": a},
        })
Path("data").mkdir(exist_ok=True)
Path("data/emails.json").write_text(json.dumps(rows, indent=2))
print(f"wrote {len(rows)} emails")`,""],
["Ask for structured output","You describe a tool whose input is the shape you want. The model fills it in.",R`# file: src/fde_lab/extract.py
from typing import Any

from pydantic import BaseModel, ValidationError

from fde_lab.llm import ask, user


class Notice(BaseModel):
    claim_id: str
    name: str
    email: str
    kind: str
    loss_date: str
    amount: float


TOOL: dict[str, Any] = {
    "tools": [{"toolSpec": {
        "name": "record_notice",
        "description": "Record the facts of a claim email. kind is one of flood, fire, wind, theft. "
                       "loss_date is YYYY-MM-DD. Use only facts in the email.",
        "inputSchema": {"json": Notice.model_json_schema()},
    }}],
    "toolChoice": {"tool": {"name": "record_notice"}},
}


def extract(email: str, client: Any = None) -> Notice | None:
    reply = ask([user(email)], tools=TOOL, client=client)
    try:
        return Notice.model_validate(reply.calls[0]["input"]) if reply.calls else None
    except ValidationError:
        return None`,""],
["Score each field","One overall number would hide which field is weak.",R`# file: scripts/score_extract.py
import json
from collections import Counter
from pathlib import Path

from fde_lab.extract import extract

rows = json.loads(Path("data/emails.json").read_text())
right: Counter[str] = Counter()
for row in rows:
    found = extract(row["email"])
    for name, expected in row["expect"].items():
        actual = getattr(found, name) if found else None
        right[name] += actual == expected
        if actual != expected:
            print(f"wrong {name}: expected {expected!r}, got {actual!r}")
for name in rows[0]["expect"]:
    print(f"{name:12}{right[name] / len(rows):.0%}")`,""],
["Run it","",R`uv run python scripts/make_emails.py
uv run python scripts/score_extract.py`,"A percentage for each field."],
["Make it harder","Add two emails: one with no amount, and one with two dates. Decide what the right answer is before you run it. Then commit.","","At least one field drops. That is your first real finding."]],
quiz:["The output is valid JSON. What do you still not know?",["Whether it parses","Whether the values are right","Whether it has the right fields"],1,"A schema guarantees the form and never the truth."]},
w02d3:{min:45,have:"llm.py from day 1.",t:[
["Write two ordinary functions","These know nothing about AI, which makes them easy to test.",R`# file: src/fde_lab/tools.py
from collections.abc import Callable
from typing import Any

POLICIES = {
    "P-100": {"holder": "Ana Ruiz", "covers": ["flood", "fire"], "deductible_pct": 2, "limit": 200000},
    "P-200": {"holder": "Ben Cole", "covers": ["fire", "theft"], "deductible_pct": 1, "limit": 150000},
}


def lookup_policy(policy_id: str) -> dict[str, Any]:
    if policy_id not in POLICIES:
        raise ValueError(f"no policy {policy_id}. Known IDs look like P-100.")
    return POLICIES[policy_id]


def estimate_deductible(limit: float, deductible_pct: float) -> dict[str, float]:
    return {"deductible": round(limit * deductible_pct / 100, 2)}


REGISTRY: dict[str, Callable[..., Any]] = {"lookup_policy": lookup_policy, "estimate_deductible": estimate_deductible}


def spec(name: str, description: str, **fields: str) -> dict[str, Any]:
    return {"toolSpec": {
        "name": name,
        "description": description,
        "inputSchema": {"json": {
            "type": "object",
            "properties": {key: {"type": kind} for key, kind in fields.items()},
            "required": list(fields),
        }},
    }}


TOOLS = {"tools": [
    spec("lookup_policy", "Get a policy's holder, covers, limit and deductible percent by its ID.",
         policy_id="string"),
    spec("estimate_deductible", "Work out the deductible in dollars. Look the policy up first.",
         limit="number", deductible_pct="number"),
]}`,""],
["Do one round by hand","Watch the four messages: question, tool request, tool result, answer.",R`# file: scripts/by_hand.py
import json

from fde_lab.llm import ask, user
from fde_lab.tools import REGISTRY, TOOLS

messages = [user("What is the deductible in dollars on policy P-100?")]
while True:
    reply = ask(messages, tools=TOOLS)
    messages.append(reply.message)
    if not reply.calls:
        break
    results = []
    for call in reply.calls:
        print("MODEL ASKS:", call["name"], json.dumps(call["input"]))
        input("Press Enter to allow this call ")
        output = REGISTRY[call["name"]](**call["input"])
        print("WE RETURN:", output)
        results.append({"toolResult": {"toolUseId": call["toolUseId"], "content": [{"json": output}]}})
    messages.append({"role": "user", "content": results})
print("ANSWER:", reply.text)`,""],
["Run it","You press Enter each time, because you are the one who acts.",R`uv run python scripts/by_hand.py`,"Two tool requests, then an answer of $4,000."],
["Test the tools without AI","Write three tests: a known policy, an unknown policy, and 2 percent of 200,000. Run them, then commit.",R`uv run pytest -q`,"23 passed."]],
quiz:["Who runs the tool?",["The model","Your program","Amazon Bedrock"],1,"The model only proposes. Your program decides, and that is where control belongs."]},
w02d4:{min:55,have:"tools.py from yesterday.",t:[
["Write the loop","Under 60 lines. The step limit stops runaway costs, and errors go back to the model.",R`# file: src/fde_lab/agent.py
import json
import sys
from collections.abc import Callable
from typing import Any

from fde_lab.llm import ask, user
from fde_lab.tools import REGISTRY, TOOLS

SYSTEM = ("You help with insurance policies. Use tools for facts. "
          "If a tool fails, read the error and correct yourself. If you can't find a fact, say so.")


def run_tool(call: dict[str, Any], registry: dict[str, Callable[..., Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {"toolUseId": call["toolUseId"]}
    try:
        result["content"] = [{"json": registry[call["name"]](**call["input"])}]
    except Exception as exc:  # noqa: BLE001 - the model needs to see every failure
        result["content"] = [{"text": f"{type(exc).__name__}: {exc}"}]
        result["status"] = "error"
    return {"toolResult": result}


def run(question: str, max_steps: int = 8, tools: dict[str, Any] = TOOLS,
        registry: dict[str, Callable[..., Any]] = REGISTRY, client: Any = None,
        log: Callable[[str], None] = print) -> dict[str, Any]:
    messages = [user(question)]
    tokens = 0
    for step in range(1, max_steps + 1):
        reply = ask(messages, system=SYSTEM, tools=tools, client=client)
        tokens += reply.tokens_in + reply.tokens_out
        messages.append(reply.message)
        if not reply.calls:
            return {"answer": reply.text, "steps": step, "tokens": tokens, "messages": messages}
        results = [run_tool(call, registry) for call in reply.calls]
        for call, result in zip(reply.calls, results):
            log(f"step {step}: {call['name']} {json.dumps(call['input'])} -> "
                f"{result['toolResult'].get('status', 'ok')}")
        messages.append({"role": "user", "content": results})
    return {"answer": "Stopped: step limit reached.", "steps": max_steps, "tokens": tokens, "messages": messages}


if __name__ == "__main__":
    outcome = run(" ".join(sys.argv[1:]))
    print(outcome["answer"])
    print(f"{outcome['steps']} steps, {outcome['tokens']} tokens")`,""],
["Ask three questions","",R`uv run python -m fde_lab.agent "What is the deductible in dollars on policy P-100?"
uv run python -m fde_lab.agent "Does policy P-200 cover flood?"
uv run python -m fde_lab.agent "What is the deductible on policy 100?"`,"The third may fail once, read the error and try P-100."],
["Break a tool","Make estimate_deductible raise RuntimeError('rating service is down'). Ask the first question again, then undo the change.","","A polite answer that admits the problem, and no crash."],
["Test the loop without AWS","A fake client returns scripted replies, so the test is fast and free.",R`# file: tests/test_agent.py
from typing import Any

from fde_lab.agent import run


class Fake:
    """Replays scripted model replies."""

    def __init__(self, *replies: list[dict[str, Any]]) -> None:
        self.replies = list(replies)

    def converse(self, **_: Any) -> dict[str, Any]:
        content = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        return {"output": {"message": {"role": "assistant", "content": content}},
                "stopReason": "end_turn", "usage": {"inputTokens": 10, "outputTokens": 5}}


def call(policy_id: str) -> list[dict[str, Any]]:
    return [{"toolUse": {"toolUseId": "t1", "name": "lookup_policy", "input": {"policy_id": policy_id}}}]


def test_recovers_from_a_tool_error() -> None:
    outcome = run("?", client=Fake(call("100"), call("P-100"), [{"text": "done"}]))
    assert outcome["answer"] == "done"
    assert outcome["steps"] == 3
    assert outcome["messages"][2]["content"][0]["toolResult"]["status"] == "error"


def test_stops_at_the_limit() -> None:
    outcome = run("?", max_steps=4, client=Fake(call("P-100")))
    assert outcome["answer"].startswith("Stopped")`,""],
["Run and commit","",R`uv run pytest -q
git add -A && git commit -m "Agent loop from scratch"`,"25 passed."]],
quiz:["Why return tool errors to the model?",["To hide them from users","So that it can correct its next step","To save tokens"],1,"An error message is an observation. With it, the agent can recover."]},
w02d5:{min:50,have:"agent.py from yesterday.",t:[
["Watch cost grow","This sends a growing conversation and records the input size.",R`# file: src/fde_lab/chat.py
from typing import Any

from fde_lab.llm import ask, user

FACTS = ["My name is Ana Ruiz.", "My policy is P-100.", "The loss was on March 15.",
         "The basement flooded.", "The water heater is ruined.", "Repairs may cost 4200 dollars."]


def size(messages: list[dict[str, Any]]) -> int:
    return sum(len(b.get("text", "")) for m in messages for b in m["content"])


def compact(messages: list[dict[str, Any]], client: Any = None) -> list[dict[str, Any]]:
    """Replace all but the last two messages with a summary."""
    old, recent = messages[:-2], messages[-2:]
    story = "\n".join(f"{m['role']}: {b['text']}" for m in old for b in m["content"] if "text" in b)
    summary = ask([user("List every fact about the claim in short bullets. Keep names, IDs, dates and "
                        "amounts exactly:\n" + story)], client=client).text
    return [user("Notes so far:\n" + summary),
            {"role": "assistant", "content": [{"text": "Understood."}]}, *recent]


def chat(turns: int, limit: int | None, client: Any = None) -> tuple[int, list[dict[str, Any]]]:
    messages: list[dict[str, Any]] = []
    total = 0
    for turn in range(turns):
        fact = FACTS[turn] if turn < len(FACTS) else f"Give me general storm safety tip number {turn}."
        messages.append(user(fact))
        reply = ask(messages, client=client)
        messages.append(reply.message)
        total += reply.tokens_in
        if limit and size(messages) > limit:
            messages = compact(messages, client)
    return total, messages


if __name__ == "__main__":
    for limit in (None, 6000):
        total, history = chat(30, limit)
        history.append(user("What are my name, policy, loss date and repair cost?"))
        print(f"limit {limit}: {total} input tokens")
        print("  " + ask(history).text.replace("\n", " "))`,""],
["Run both versions","This makes about 65 calls and takes a few minutes.",R`uv run python -m fde_lab.chat`,"The compacted run uses far fewer input tokens. Check that all four facts survived."],
["Find where it breaks","Lower the limit from 6000 to 1500 and run again. Note which fact is lost first, if any.","","A row for your notes: limit, tokens, facts kept."],
["Protect key facts","Keep claim ID, policy, date and amount in a small dictionary outside the conversation, and add it to every request. Run again.","","All four facts survive at any limit."],
["Commit with your numbers","Put the before and after table in the commit message or README.",R`git add -A && git commit -m "Compact context, keep key facts"`,""]],
quiz:["Input per call grows steadily as you chat. Total input over n turns grows roughly with...",["n","n squared","log n"],1,"Each turn resends everything before it, so the total grows with the square."]},
w02d6:{min:100,have:"This week's agent.",t:[
["Write 15 questions with answers","Mix three kinds: single tool, two tools, and unanswerable. Check answers with code, not by eye.",R`# file: scripts/eval_agent.py
import sys

from fde_lab.agent import run

CASES = [
    ("What is the deductible in dollars on policy P-100?", ["4,000", "4000"]),
    ("What is the deductible in dollars on policy P-200?", ["1,500", "1500"]),
    ("Who holds policy P-200?", ["Ben Cole"]),
    # Add 12 more, including at least three with no available answer.
]

passed = tokens = 0
for question, accepted in CASES:
    outcome = run(question, log=lambda _: None)
    good = any(text.lower() in outcome["answer"].lower() for text in accepted)
    passed += good
    tokens += outcome["tokens"]
    if not good:
        print("MISS:", question, "->", outcome["answer"])
print(f"{passed}/{len(CASES)} passed, {tokens // len(CASES)} tokens each")
sys.exit(passed < len(CASES))`,""],
["Measure the baseline","",R`uv run python scripts/eval_agent.py`,"A score and tokens per question. Write both down."],
["Make the descriptions worse","In tools.py, change both descriptions to one vague word, such as data. Run again.","","Usually a lower score or more tokens. Record it."],
["Make them better","Say when to use each tool, when not to, and what the ID looks like. Run again.","","A table with three rows: baseline, vague, improved."],
["Record a two-minute demo","Show a question that needs two tools, a failure with recovery, and your table.","",""],
["Tag it","",R`git add -A && git commit -m "Evaluate tool descriptions"
git tag v0.2`,""]]},
w02d7:{min:60,have:"The Toolformer paper, linked above.",t:[
["Predict","How could a model teach itself when to call a tool? Write a guess.","",""],
["Read for the method","Find how the authors decide which tool calls to keep for training.","",""],
["Compare","Make two columns: Toolformer, and your agent. Compare who chooses the tool, when, and how mistakes are handled.",R`# file: papers/toolformer.md
# Toolformer
- Claim:
- Method:
- Evidence:
- Weakness:
- Use to me:`,""],
["Leadership page","Write one page on this week's leadership theme.","",""]]},
w03d1:{min:50,have:"Your AWS account from the lessons on the agent loop. Expected cost today: none.",t:[
["Sign in and name things","A tag on everything makes cost and clean-up simple.",R`aws login
export AWS_REGION=us-east-1
export ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo $ACCOUNT_ID`,"Your 12-digit account number."],
["Check the budget from the terminal","",R`aws budgets describe-budgets --account-id $ACCOUNT_ID \
  --query "Budgets[].{name:BudgetName,limit:BudgetLimit.Amount,spent:CalculatedSpend.ActualSpend.Amount}" --output table`,"Your $25 budget and what you have spent."],
["Add a forecast alert","In the console, edit the budget. Add an alert for when forecasted cost passes 100 percent, sent to your email.","","Two kinds of alert: actual and forecast."],
["Write a stock-take script","Run it once a week. It lists what can cost money.",R`# file: scripts/whats_running.sh
#!/usr/bin/env bash
set -euo pipefail
echo "== ECS services"
for cluster in $(aws ecs list-clusters --query "clusterArns[]" --output text); do
  aws ecs list-services --cluster "$cluster" --query "serviceArns[]" --output text
done
echo "== Load balancers"
aws elbv2 describe-load-balancers --query "LoadBalancers[].LoadBalancerName" --output text
echo "== Databases"
aws rds describe-db-instances --query "DBInstances[].DBInstanceIdentifier" --output text
echo "== Lambda functions"
aws lambda list-functions --query "Functions[].FunctionName" --output text
echo "== Buckets"
aws s3 ls`,""],
["Run it","",R`bash scripts/whats_running.sh
git add -A && git commit -m "List running resources"`,"Mostly empty sections, which is what you want."]],
quiz:["Your budget alert fires. What has AWS stopped?",["All services","New services only","Nothing"],2,"An alert informs you. You, or automation that you write, must act."]},
w03d2:{min:50,have:"Terminal signed in to AWS. Expected cost: none.",t:[
["Say who may use the role","A trust policy answers: who can become this?",R`# file: infra/trust-ecs.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "ecs-tasks.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}`,""],
["Say what it may do","Only model calls to one model. Replace ACCOUNT_ID with your number.",R`# file: infra/claims-api-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "UseOneModel",
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": [
        "arn:aws:bedrock:us-east-1:ACCOUNT_ID:inference-profile/us.amazon.nova-2-lite-v1:0",
        "arn:aws:bedrock:*::foundation-model/amazon.nova-2-lite-v1:0"
      ]
    }
  ]
}`,""],
["Create the role","",R`aws iam create-role --role-name claims-api-task \
  --assume-role-policy-document file://infra/trust-ecs.json
aws iam put-role-policy --role-name claims-api-task \
  --policy-name use-one-model --policy-document file://infra/claims-api-policy.json`,""],
["Prove what it can and can't do","The simulator tests a role without using it.",R`aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::$ACCOUNT_ID:role/claims-api-task \
  --action-names bedrock:InvokeModel s3:GetObject iam:CreateUser \
  --resource-arns "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-2-lite-v1:0" \
  --query "EvaluationResults[].[EvalActionName,EvalDecision]" --output table`,"InvokeModel is allowed. The other two are implicitDeny."],
["Explain it","Write one sentence for each permission: why it is needed. Then commit.",R`git add -A && git commit -m "Least-privilege role for the claims API"`,""]],
quiz:["A policy doesn't mention s3:GetObject. What happens?",["It is denied","It is allowed","It asks you"],0,"IAM denies by default. Access needs an explicit allow."]},
w03d3:{min:75,have:"Docker running, and the image from the lessons on Python. A load balancer and container cost money by the hour, so finish with the clean-up task.",t:[
["Add a simple key check","Anonymous callers are refused. In api.py, add these lines, and add dependencies=[Depends(check_key)] to the three claims routes' decorators. Leave /health open.",R`import os
from fastapi import Depends, Header

def check_key(x_api_key: str = Header(default="")) -> None:
    if x_api_key != os.environ.get("API_KEY", "dev"):
        raise HTTPException(401, "missing or wrong API key")`,"Update your tests to send the header X-API-Key: dev. They should pass again."],
["Push the image to AWS","Fargate runs x86 by default, so build for that.",R`aws ecr create-repository --repository-name claims-desk
export REPO=$ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/claims-desk
aws ecr get-login-password | docker login --username AWS --password-stdin $ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com
docker build --platform linux/amd64 -t $REPO:v1 .
docker push $REPO:v1`,"The push ends with a digest."],
["Create the two roles that ECS needs","One lets ECS start your container. The other lets it manage the load balancer.",R`aws iam create-role --role-name ecsTaskExecutionRole --assume-role-policy-document file://infra/trust-ecs.json
aws iam attach-role-policy --role-name ecsTaskExecutionRole \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
sed 's/ecs-tasks/ecs/' infra/trust-ecs.json > infra/trust-ecs-infra.json
aws iam create-role --role-name ecsInfrastructureRoleForExpressServices --assume-role-policy-document file://infra/trust-ecs-infra.json
aws iam attach-role-policy --role-name ecsInfrastructureRoleForExpressServices \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSInfrastructureRoleforExpressGatewayServices`,"If the last policy name is not found, open the ECS console, choose Express Mode and let it create this role."],
["Deploy with Express Mode","It sets up Fargate, a load balancer, HTTPS and scaling. Pick your own key.",R`export API_KEY=$(openssl rand -hex 16); echo $API_KEY
aws ecs create-express-gateway-service --service-name claims-desk \
  --execution-role-arn arn:aws:iam::$ACCOUNT_ID:role/ecsTaskExecutionRole \
  --infrastructure-role-arn arn:aws:iam::$ACCOUNT_ID:role/ecsInfrastructureRoleForExpressServices \
  --task-role-arn arn:aws:iam::$ACCOUNT_ID:role/claims-api-task \
  --health-check-path /health \
  --primary-container "{\"image\":\"$REPO:v1\",\"containerPort\":8000,\"environment\":[{\"name\":\"API_KEY\",\"value\":\"$API_KEY\"}]}"`,"JSON with a service ARN. The URL appears in the ECS console after a few minutes."],
["Test the front door","Set URL to the address in the console.",R`export URL=https://your-service-address
curl -s $URL/health
curl -s -o /dev/null -w "%{http_code}\n" $URL/claims/C-1001
curl -s -o /dev/null -w "%{http_code}\n" -H "X-API-Key: $API_KEY" $URL/claims/C-1001`,"ok, then 401, then 404. The 404 proves that your key was accepted."],
["Clean up","Use the service ARN from the deploy step. Tomorrow's lab does not need it.",R`aws ecs delete-express-gateway-service --service-arn YOUR_SERVICE_ARN
bash scripts/whats_running.sh`,"The service drains and disappears. Commit your changes."]],
quiz:["Each request takes 20 s, and 3 arrive per second. About how many are in progress?",["3","20","60"],2,"Little's law: 3 per second times 20 seconds is 60."]},
w03d4:{min:60,have:"Signed in to AWS. Athena charges by data scanned; this data is tiny.",t:[
["Move the key into Secrets Manager","Secrets cost a small monthly fee each, so delete it when the project ends.",R`aws secretsmanager create-secret --name claims-desk/api-key --secret-string "$(openssl rand -hex 16)"
aws secretsmanager describe-secret --secret-id claims-desk/api-key --query "[Name,ARN]"`,"A name and an ARN. The value is not shown."],
["Make 5,000 policies","",R`# file: scripts/make_policies.py
import csv
import random
from pathlib import Path

random.seed(7)
Path("data/policies").mkdir(parents=True, exist_ok=True)
Path("data/losses").mkdir(parents=True, exist_ok=True)
states, kinds = ["NC", "FL", "TX", "NY", "CA"], ["flood", "fire", "wind", "theft"]
with open("data/policies/policies.csv", "w", newline="") as p, open("data/losses/losses.csv", "w", newline="") as q:
    policies, losses = csv.writer(p), csv.writer(q)
    for i in range(5000):
        premium = random.randint(400, 6000)
        policies.writerow([f"P-{i:05}", random.choice(states), random.choice(kinds), premium])
        if random.random() < 0.12:
            losses.writerow([f"P-{i:05}", f"2026-{random.randint(1, 12):02}-15", random.randint(500, 40000)])
print("done")`,""],
["Upload to S3","Bucket names are global, so your account number makes it unique.",R`uv run python scripts/make_policies.py
export LAKE=claims-lake-$ACCOUNT_ID
aws s3 mb s3://$LAKE
aws s3 cp data/policies s3://$LAKE/policies --recursive
aws s3 cp data/losses s3://$LAKE/losses --recursive`,""],
["Create the tables","Open Athena in the console. In settings, set the result location to s3://YOUR_BUCKET/results/. Then run each statement on its own, with your bucket name.",R`CREATE DATABASE claims;

CREATE EXTERNAL TABLE claims.policies (policy_id string, state string, kind string, premium int)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' LOCATION 's3://YOUR_BUCKET/policies/';

CREATE EXTERNAL TABLE claims.losses (policy_id string, loss_date string, amount int)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' LOCATION 's3://YOUR_BUCKET/losses/';`,"Two tables in the left panel."],
["Ask an underwriting question","Which segments cost more than they earn?",R`SELECT p.state, p.kind,
       count(DISTINCT p.policy_id) AS policies,
       round(100.0 * sum(coalesce(l.amount, 0)) / sum(p.premium), 1) AS loss_ratio_pct,
       rank() OVER (ORDER BY 1.0 * sum(coalesce(l.amount, 0)) / sum(p.premium) DESC) AS worst
FROM claims.policies p
LEFT JOIN claims.losses l ON p.policy_id = l.policy_id
GROUP BY p.state, p.kind
ORDER BY worst;`,"20 rows, worst first."],
["Write four more","Losses by month, largest five losses, share of policies with a loss, and average loss by kind. Save them in infra/queries.sql and commit.","",""]],
quiz:["One claim is updated many times a day. Where does it belong?",["A transactional database","S3 and Athena","A spreadsheet"],0,"Many small, consistent writes suit a transactional database. Athena suits questions about all claims."]},
w03d5:{min:50,have:"Your claims API running locally. CloudWatch cost for this lab is very small.",t:[
["Log in JSON with a trace ID","Each request gets an ID that appears in every line about it.",R`# file: src/fde_lab/logs.py
import json
import logging
import sys
import time
import uuid
from contextvars import ContextVar
from typing import Any

trace_id: ContextVar[str] = ContextVar("trace_id", default="-")


def new_trace() -> str:
    value = uuid.uuid4().hex[:12]
    trace_id.set(value)
    return value


def log(event: str, **fields: Any) -> None:
    line = {"time": round(time.time(), 3), "event": event, "trace": trace_id.get(), **fields}
    logging.getLogger("claims").info(json.dumps(line))


logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(message)s")`,""],
["Use it in the API","Add this below app = FastAPI(...) in api.py.",R`import time
from collections.abc import Awaitable, Callable

from fastapi import Request, Response

from fde_lab.logs import log, new_trace

@app.middleware("http")
async def trace(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    value = new_trace()
    began = time.perf_counter()
    response = await call_next(request)
    log("request", path=request.url.path, status=response.status_code,
        ms=round((time.perf_counter() - began) * 1000))
    response.headers["X-Trace-Id"] = value
    return response`,"Run uv run ruff check --fix . to tidy the imports. Then start the server and send a request. One JSON line appears."],
["Send test logs to CloudWatch","This writes 40 events, five of them failures.",R`# file: scripts/send_logs.py
import json
import time

import boto3

logs = boto3.client("logs")
group, stream = "/claims-desk/lab", f"run-{int(time.time())}"
if not logs.describe_log_groups(logGroupNamePrefix=group)["logGroups"]:
    logs.create_log_group(logGroupName=group)
    logs.put_retention_policy(logGroupName=group, retentionInDays=7)
logs.create_log_stream(logGroupName=group, logStreamName=stream)
now = int(time.time() * 1000)
events = []
for i in range(40):
    failed = i % 8 == 3
    line = {"event": "extract_failed" if failed else "extract_ok", "trace": f"t{i:03}",
            "field": "amount" if failed else None, "ms": 300 + 20 * i}
    events.append({"timestamp": now + i, "message": json.dumps(line)})
logs.put_log_events(logGroupName=group, logStreamName=stream, logEvents=events)
print(f"sent {len(events)} events to {group}")`,""],
["Find the failures","In the console, open CloudWatch, then Logs Insights. Choose /claims-desk/lab and run this.",R`fields @timestamp, trace, field, ms
| filter event = "extract_failed"
| sort @timestamp desc`,"Five rows, all with field amount."],
["Turn failures into a metric","",R`uv run python scripts/send_logs.py
aws logs put-metric-filter --log-group-name /claims-desk/lab --filter-name failed-extractions \
  --filter-pattern '{ $.event = "extract_failed" }' \
  --metric-transformations metricName=FailedExtractions,metricNamespace=ClaimsDesk,metricValue=1`,"Run send_logs.py again. In a few minutes, CloudWatch Metrics shows ClaimsDesk."],
["Race the clock","Ask someone to change one value in send_logs.py without telling you. Find what changed in under two minutes, using only Logs Insights. Then commit.","",""]],
quiz:["Every call returns 200, yet customers get wrong answers. What was missing from the logs?",["Decisions and their inputs","More servers","Longer retention"],0,"Agents can fail politely. Log what was decided, and on what evidence."]},
w03d6:{min:110,have:"The API, the agent, Docker, and the roles from the lesson Deploy a container.",t:[
["Add an agent route","The question goes in, and the answer, steps and trace come out.",R`from pydantic import BaseModel, Field
from fde_lab.agent import run

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)

@app.post("/ask", dependencies=[Depends(check_key)])
def ask_agent(body: Question) -> dict[str, object]:
    outcome = run(body.question, max_steps=6, log=lambda line: log("tool", detail=line))
    return {"answer": outcome["answer"], "steps": outcome["steps"], "tokens": outcome["tokens"]}`,"It works locally with your own AWS sign-in."],
["Test it without AWS","Replace run with a fake in the test, using pytest's monkeypatch. Check that a missing key returns 401.",R`uv run pytest -q`,"All tests pass."],
["Build, push and deploy version 2","Repeat the push from the lesson Deploy a container, with the tag v2. Read the key from Secrets Manager, then run the Express Mode command again with $REPO:v2.",R`export API_KEY=$(aws secretsmanager get-secret-value --secret-id claims-desk/api-key --query SecretString --output text)
docker build --platform linux/amd64 -t $REPO:v2 . && docker push $REPO:v2`,"The container calls Bedrock with its own role, not with your sign-in."],
["Ask it from outside","",R`curl -s $URL/ask -H "X-API-Key: $API_KEY" -H "Content-Type: application/json" \
  -d '{"question":"What is the deductible in dollars on policy P-100?"}'`,"An answer of $4,000, with steps and tokens."],
["Draw it on one page","Boxes: caller, load balancer, container, Bedrock, Secrets Manager, CloudWatch. Mark each trust boundary and its weakest point.","",""],
["Clean up","Delete the Express Mode service, then run your stock-take.",R`bash scripts/whats_running.sh
git add -A && git commit -m "Agent on AWS" && git tag v0.3`,"No ECS services listed."]]},
w03d7:{min:60,have:"The chain-of-thought paper, linked above.",t:[
["Predict","Will showing its working help a model with deductible questions? By how much?","",""],
["Run a small experiment","Ask ten multi-step deductible questions twice: once asking for only the number, and once asking for steps first. Score both with code.","","Two scores out of ten."],
["Read the results section","Find how the effect changes with model size.","",""],
["Write your note","Include your own numbers, and how noisy ten questions are.",R`# file: papers/chain-of-thought.md
# Chain-of-thought
- Claim:
- Method:
- Evidence:
- My ten-question result:
- Weakness:
- Use to me:`,""]]},
w04d1:{min:60,have:"A second email address, or a plus address such as you+prod@example.com. Expected cost: none.",t:[
["Create an organization","In the console, open AWS Organizations and create one. Then add an account called claims-prod with your second email.","","Two accounts in the tree."],
["Turn on IAM Identity Center","Create a user for yourself, a group called builders, and a permission set from the predefined AdministratorAccess. Assign the group to the original account only.","","A sign-in link for your access portal."],
["Give production less access","Create a permission set from ReadOnlyAccess, and assign it to builders for claims-prod. You will deploy there through a pipeline, and not by hand.","","The portal shows two accounts with different roles."],
["Sign in with named profiles","",R`aws configure sso
aws sts get-caller-identity --profile dev
aws sts get-caller-identity --profile prod`,"Both show assumed-role. Neither shows root."],
["Try to break the rule","",R`aws s3 mb s3://should-fail-$RANDOM --profile prod`,"AccessDenied. That is success."],
["Write it down","List each human role and each workload role from last week. Note who can become it, and for how long. Then commit.","",""]],
quiz:["Why separate development and production accounts?",["It is cheaper","A mistake in one can't reach the other","Bedrock requires it"],1,"An account is a strong boundary, so it limits the damage from mistakes and attacks."]},
w04d2:{min:55,have:"The extraction set from the lessons on the agent loop.",t:[
["Score two models","In extract.py, add a model argument and pass it to ask. In score_extract.py, loop over LITE and PRO, and record total time and tokens.",R`from fde_lab.llm import LITE, PRO

for model in (LITE, PRO):
    print("==", model)
    # run the scoring loop here with extract(row["email"], model=model)`,"Two blocks of scores."],
["Fill in the table","Columns: accuracy on the weakest field, median time, and cost per 1,000 emails.","","One table with two rows."],
["Create a guardrail","This blocks one topic and masks email addresses.",R`aws bedrock create-guardrail --name claims-basic \
  --blocked-input-messaging "I can't help with that." \
  --blocked-outputs-messaging "I can't share that." \
  --topic-policy-config '{"topicsConfig":[{"name":"LegalAdvice","type":"DENY","definition":"Requests for legal advice about suing an insurer or another person."}]}' \
  --sensitive-information-policy-config '{"piiEntitiesConfig":[{"type":"EMAIL","action":"ANONYMIZE"}]}'`,"A guardrailId and version DRAFT."],
["Test it","Use the ID from the last step.",R`aws bedrock-runtime apply-guardrail --guardrail-identifier YOUR_ID --guardrail-version DRAFT \
  --source INPUT --content '[{"text":{"text":"Should I sue my insurer?"}}]' --query action
aws bedrock-runtime apply-guardrail --guardrail-identifier YOUR_ID --guardrail-version DRAFT \
  --source OUTPUT --content '[{"text":{"text":"Write to ana@example.com"}}]' --query "outputs[0].text"`,"GUARDRAIL_INTERVENED, then the address replaced by {EMAIL}."],
["Recommend one model","Write three sentences: your choice, the evidence, and what would change your mind. Commit.","",""]],
quiz:["Model A is slower, dearer and less accurate than B. A is...",["dominated","on the Pareto frontier","a good backup by definition"],0,"B is better on every measure, so A is dominated and can be dropped."]},
w04d3:{min:75,have:"Signed in with your dev profile. Lambda, S3 and SQS cost almost nothing at this scale.",t:[
["Write the function","The conditional write is the key line: it makes repeats harmless.",R`# file: lambda/handler.py
import json
import os
import urllib.parse

import boto3
from botocore.exceptions import ClientError

s3, db = boto3.client("s3"), boto3.client("dynamodb")


def handler(event, _context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        claim = json.loads(s3.get_object(Bucket=bucket, Key=key)["Body"].read())
        if "claim_id" not in claim:
            raise ValueError(f"{key} has no claim_id")
        try:
            db.put_item(
                TableName=os.environ["TABLE"],
                Item={"claim_id": {"S": claim["claim_id"]}, "body": {"S": json.dumps(claim)}},
                ConditionExpression="attribute_not_exists(claim_id)",
            )
            print(json.dumps({"event": "stored", "claim_id": claim["claim_id"]}))
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
            print(json.dumps({"event": "duplicate_ignored", "claim_id": claim["claim_id"]}))`,""],
["Create the table and the failure queue","",R`export INBOX=claims-inbox-$ACCOUNT_ID
aws dynamodb create-table --table-name claims --billing-mode PAY_PER_REQUEST \
  --attribute-definitions AttributeName=claim_id,AttributeType=S --key-schema AttributeName=claim_id,KeyType=HASH
aws sqs create-queue --queue-name claims-failed
aws s3 mb s3://$INBOX`,""],
["Create the function's role","",R`sed 's/ecs-tasks/lambda/' infra/trust-ecs.json > infra/trust-lambda.json
aws iam create-role --role-name claims-intake --assume-role-policy-document file://infra/trust-lambda.json
aws iam attach-role-policy --role-name claims-intake --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam put-role-policy --role-name claims-intake --policy-name intake --policy-document "{
 \"Version\":\"2012-10-17\",\"Statement\":[
 {\"Effect\":\"Allow\",\"Action\":\"s3:GetObject\",\"Resource\":\"arn:aws:s3:::$INBOX/*\"},
 {\"Effect\":\"Allow\",\"Action\":\"dynamodb:PutItem\",\"Resource\":\"arn:aws:dynamodb:us-east-1:$ACCOUNT_ID:table/claims\"},
 {\"Effect\":\"Allow\",\"Action\":\"sqs:SendMessage\",\"Resource\":\"arn:aws:sqs:us-east-1:$ACCOUNT_ID:claims-failed\"}]}"`,""],
["Deploy and connect it","Failures go to the queue after two retries.",R`(cd lambda && zip -q ../intake.zip handler.py)
aws lambda create-function --function-name claims-intake --runtime python3.13 --handler handler.handler \
  --zip-file fileb://intake.zip --role arn:aws:iam::$ACCOUNT_ID:role/claims-intake \
  --environment Variables={TABLE=claims} --timeout 20 \
  --dead-letter-config TargetArn=arn:aws:sqs:us-east-1:$ACCOUNT_ID:claims-failed
aws lambda add-permission --function-name claims-intake --statement-id s3 --action lambda:InvokeFunction \
  --principal s3.amazonaws.com --source-arn arn:aws:s3:::$INBOX --source-account $ACCOUNT_ID
aws s3api put-bucket-notification-configuration --bucket $INBOX --notification-configuration \
  "{\"LambdaFunctionConfigurations\":[{\"LambdaFunctionArn\":\"arn:aws:lambda:us-east-1:$ACCOUNT_ID:function:claims-intake\",\"Events\":[\"s3:ObjectCreated:*\"]}]}"`,"If create-function says the role can't be assumed, wait ten seconds and try again."],
["Send one claim twice, and one bad file","",R`echo '{"claim_id":"C-3001","amount":900}' > /tmp/good.json
echo '{"amount":900}' > /tmp/bad.json
aws s3 cp /tmp/good.json s3://$INBOX/a.json
aws s3 cp /tmp/good.json s3://$INBOX/b.json
aws s3 cp /tmp/bad.json s3://$INBOX/bad.json
sleep 10
aws dynamodb scan --table-name claims --query Count
aws logs tail /aws/lambda/claims-intake --since 5m`,"Count is 1. The log shows stored, duplicate_ignored and an error."],
["Look in the failure queue","Retries take about three minutes. Commit while you wait.",R`aws sqs get-queue-attributes --queue-url $(aws sqs get-queue-url --queue-name claims-failed --query QueueUrl --output text) \
  --attribute-names ApproximateNumberOfMessages`,"One message, waiting for a person."]],
quiz:["Why not check the table first, and then write?",["It costs more","Two copies could both pass the check","DynamoDB forbids it"],1,"Between check and write, another copy can slip in. One conditional write closes that gap."]},
w04d4:{min:75,have:"Terraform installed. You will rebuild yesterday's system from code.",t:[
["Delete yesterday's hand-made resources","From now on, code creates them.",R`aws lambda delete-function --function-name claims-intake
aws s3 rb s3://$INBOX --force
aws dynamodb delete-table --table-name claims
aws sqs delete-queue --queue-url $(aws sqs get-queue-url --queue-name claims-failed --query QueueUrl --output text)
aws iam delete-role-policy --role-name claims-intake --policy-name intake
aws iam detach-role-policy --role-name claims-intake --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name claims-intake`,""],
["Describe the system","Read it top to bottom. Each block is one thing you made by hand yesterday.",R`# file: infra/intake/main.tf
terraform {
  required_providers {
    aws     = { source = "hashicorp/aws" }
    archive = { source = "hashicorp/archive" }
  }
}

variable "region" { default = "us-east-1" }

provider "aws" {
  region = var.region
  default_tags { tags = { project = "claims-desk" } }
}

data "aws_caller_identity" "me" {}

resource "aws_s3_bucket" "inbox" {
  bucket        = "claims-inbox-@@{data.aws_caller_identity.me.account_id}"
  force_destroy = true
}

resource "aws_dynamodb_table" "claims" {
  name         = "claims"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "claim_id"
  attribute {
    name = "claim_id"
    type = "S"
  }
}

resource "aws_sqs_queue" "failed" { name = "claims-failed" }

data "archive_file" "code" {
  type        = "zip"
  source_file = "@@{path.module}/../../lambda/handler.py"
  output_path = "@@{path.module}/intake.zip"
}

resource "aws_iam_role" "intake" {
  name = "claims-intake"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "lambda.amazonaws.com" } }]
  })
}

resource "aws_iam_role_policy_attachment" "logs" {
  role       = aws_iam_role.intake.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_iam_role_policy" "intake" {
  role = aws_iam_role.intake.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = "s3:GetObject", Resource = "@@{aws_s3_bucket.inbox.arn}/*" },
      { Effect = "Allow", Action = "dynamodb:PutItem", Resource = aws_dynamodb_table.claims.arn },
      { Effect = "Allow", Action = "sqs:SendMessage", Resource = aws_sqs_queue.failed.arn },
    ]
  })
}

resource "aws_lambda_function" "intake" {
  function_name    = "claims-intake"
  runtime          = "python3.13"
  handler          = "handler.handler"
  filename         = data.archive_file.code.output_path
  source_code_hash = data.archive_file.code.output_base64sha256
  role             = aws_iam_role.intake.arn
  timeout          = 20
  environment { variables = { TABLE = aws_dynamodb_table.claims.name } }
  dead_letter_config { target_arn = aws_sqs_queue.failed.arn }
  depends_on = [aws_iam_role_policy.intake]
}

resource "aws_lambda_permission" "s3" {
  action         = "lambda:InvokeFunction"
  function_name  = aws_lambda_function.intake.function_name
  principal      = "s3.amazonaws.com"
  source_arn     = aws_s3_bucket.inbox.arn
  source_account = data.aws_caller_identity.me.account_id
}

resource "aws_s3_bucket_notification" "inbox" {
  bucket = aws_s3_bucket.inbox.id
  lambda_function {
    lambda_function_arn = aws_lambda_function.intake.arn
    events              = ["s3:ObjectCreated:*"]
  }
  depends_on = [aws_lambda_permission.s3]
}

output "inbox" { value = aws_s3_bucket.inbox.bucket }`,""],
["Plan, then apply","Always read the plan. It is the list of changes.",R`printf ".terraform/\n*.tfstate*\n*.zip\n" >> .gitignore
cd infra/intake
terraform init
terraform plan
terraform apply`,"Plan: 9 to add, 0 to change, 0 to destroy. If Terraform can't use your sign-in, run the commands with your SSO profile: AWS_PROFILE=dev."],
["Test it again","Send the two good files and the bad one, as yesterday.",R`export INBOX=$(terraform output -raw inbox)
aws s3 cp /tmp/good.json s3://$INBOX/a.json
aws s3 cp /tmp/good.json s3://$INBOX/b.json
sleep 10; aws dynamodb scan --table-name claims --query Count`,"1"],
["Cause drift","In the console, change the function's timeout to 5 seconds. Then plan again.",R`terraform plan`,"It shows timeout 5 -> 20. Apply to repair it."],
["Prove that you can rebuild","",R`terraform destroy
terraform apply
cd ../.. && git add -A && git commit -m "Claims intake as code"`,"The same system comes back in a few minutes."]],
quiz:["Why keep terraform.tfstate out of Git?",["It is too large","It can contain secrets and changes often","Terraform forbids it"],1,"State can hold sensitive values, and shared state needs locking. Teams keep it in a protected remote store."]},
w04d5:{min:80,have:"A private GitHub repo with your fde-lab code pushed to it.",t:[
["Store Terraform state safely","The pipeline and your laptop must share one state. Create a bucket, then add this block inside terraform { } in main.tf, with your bucket name.",R`# In the terminal first:
#   aws s3 mb s3://claims-state-$ACCOUNT_ID
#   aws s3api put-bucket-versioning --bucket claims-state-$ACCOUNT_ID --versioning-configuration Status=Enabled
backend "s3" {
  bucket       = "claims-state-YOUR_ACCOUNT_ID"
  key          = "intake.tfstate"
  region       = "us-east-1"
  use_lockfile = true
}`,"Run terraform init -migrate-state in infra/intake and answer yes."],
["Let GitHub prove who it is","Replace OWNER and REPO. Only the main branch of this one repo can use the role.",R`# file: infra/github/main.tf
provider "aws" { region = "us-east-1" }

variable "repo" { description = "OWNER/REPO" }

resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

resource "aws_iam_role" "deploy" {
  name = "github-deploy"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = aws_iam_openid_connect_provider.github.arn }
      Condition = { StringEquals = {
        "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
        "token.actions.githubusercontent.com:sub" = "repo:@@{var.repo}:environment:staging"
      } }
    }]
  })
}

# Broad for learning. In the lessons on secure agents you will replace this with exact permissions.
resource "aws_iam_role_policy_attachment" "deploy" {
  role       = aws_iam_role.deploy.name
  policy_arn = "arn:aws:iam::aws:policy/AdministratorAccess"
}

output "role" { value = aws_iam_role.deploy.arn }`,"Run terraform init and terraform apply -var repo=OWNER/REPO in infra/github."],
["Create the environment in GitHub","In the repo's Settings, open Environments and create staging. Limit it to the main branch. If your plan offers required reviewers, add yourself. Then, under Variables, add AWS_ROLE with the role ARN.","","staging is listed with its rule."],
["Write the pipeline","Tests run on every push. Deployment runs only from main.",R`# file: .github/workflows/ship.yml
name: ship
on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
      - run: uv sync --frozen
      - run: uv run ruff check .
      - run: uv run mypy src
      - run: uv run pytest -q

  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: staging
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: @@{{ vars.AWS_ROLE }}
          aws-region: us-east-1
      - uses: hashicorp/setup-terraform@v3
      - run: terraform init
        working-directory: infra/intake
      - run: terraform apply -auto-approve
        working-directory: infra/intake`,""],
["Watch it run","",R`git add -A && git commit -m "Ship through a pipeline" && git push`,"test turns green, then deploy runs."],
["Prove that bad code can't ship","On a branch, break a test and open a pull request.","","test fails and deploy is skipped. Close the pull request."]],
quiz:["What does OIDC replace here?",["GitHub accounts","Long-lived AWS keys stored in GitHub","Terraform"],1,"GitHub presents a signed identity, and AWS returns credentials that expire soon."]},
w04d6:{min:120,have:"Everything from weeks 1 to 4.",t:[
["Join the parts","Extend the Lambda: when an uploaded file ends in .txt, treat it as an email. Extract the claim with Bedrock, validate it, then store it. Add bedrock:InvokeModel for your one model to the role in Terraform.","","An email dropped in S3 becomes a stored, validated claim."],
["Package the dependency","Pydantic must travel with the function. Point archive_file at the build folder.",R`uv pip install --target build --python-version 3.13 --python-platform x86_64-manylinux2014 pydantic
cp lambda/handler.py build/ && cp -r src/fde_lab build/`,"The function runs without an import error."],
["Measure the promise","Upload your ten emails. Record the time from upload to stored claim, the fields that were right, and the cost.","","Median time, accuracy by field, cost per claim."],
["Compare three homes for this job","One page on Lambda, Fargate and AgentCore Runtime. Cover start-up time, longest run, cost when idle, and effort to operate. Link each claim to an AWS page.","","A clear choice for a customer you name."],
["Present it","Five minutes to one person: the problem, a live demo, three numbers, one limit, and your ask.","",""],
["Release and clean up","",R`git add -A && git commit -m "Claims desk v1" && git tag v1.0 && git push --tags
(cd infra/intake && terraform destroy)
bash scripts/whats_running.sh`,"Project 1 is complete, and the bill has stopped growing."]]},
w04d7:{min:60,have:"Attention is all you need, sections 1 to 3.",t:[
["Read three sections","Stop at each figure, and explain it aloud before you read on.","",""],
["Compute attention by hand","Two tokens, tiny numbers. Predict which token gets more weight first.",R`# file: scripts/attention_toy.py
import math

Q = [1.0, 0.0]
K = [[1.0, 0.0], [0.0, 1.0]]
V = [[10.0, 0.0], [0.0, 10.0]]

scores = [sum(q * k for q, k in zip(Q, key)) / math.sqrt(len(Q)) for key in K]
total = sum(math.exp(s) for s in scores)
weights = [math.exp(s) / total for s in scores]
output = [sum(w * v[i] for w, v in zip(weights, V)) for i in range(2)]
print("scores ", [round(s, 3) for s in scores])
print("weights", [round(w, 3) for w in weights])
print("output ", [round(o, 3) for o in output])`,"Weights of about 0.67 and 0.33."],
["Draw it","From memory, draw scaled dot-product attention with Q, K, V and their shapes. Check it against the paper.","",""],
["List five questions","Save them. You will answer them in the lessons on the inside of a model.",R`# file: papers/attention.md
# Attention, first reading
1.
2.
3.
4.
5.`,""],
["Month-one review","Write one page: what you can build now, your weakest skill, and one thing to change in month two.","",""]]}
};
