import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from fde_lab.webhooks import Inbox, build, sign


@pytest.fixture
def setup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[TestClient, Inbox, list[str]]:
    monkeypatch.setenv("WEBHOOK_SECRET", "lab")
    inbox, calls = Inbox(str(tmp_path / "w.db")), []
    return TestClient(build(inbox, calls.append)), inbox, calls


def send(client: TestClient, event: str, version: int, state: str) -> str:
    body = json.dumps({"event": event, "record": "C-1", "version": version, "state": state}).encode()
    return str(client.post("/hook", content=body, headers={"X-Signature": sign(body)}).json()["result"])


def test_twice_and_out_of_order(setup: tuple[TestClient, Inbox, list[str]]) -> None:
    client, inbox, calls = setup
    assert send(client, "e-2", 2, "closed") == "saved"
    assert send(client, "e-2", 2, "closed").startswith("duplicate")
    assert send(client, "e-1", 1, "open").startswith("older")
    assert inbox.state("C-1") == "closed" and calls == ["C-1"]


def test_a_forged_call_is_refused(setup: tuple[TestClient, Inbox, list[str]]) -> None:
    client, inbox, _ = setup
    assert client.post("/hook", content=b"{}", headers={"X-Signature": "guess"}).status_code == 401
    assert inbox.state("C-1") == ""
