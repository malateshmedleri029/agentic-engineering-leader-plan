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
    assert client.get("/claims/C-9999").status_code == 404
