import asyncio
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import httpx
import pytest

from fde_lab import carrier, repairer

JOB = {"id": "J-1", "kind": "kitchen", "hours": 10}


@pytest.fixture(autouse=True)
def companies(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = Path("scripts/partner_keys.py").resolve()
    monkeypatch.chdir(tmp_path)
    subprocess.run([sys.executable, str(script), "carrier", "stranger"], check=True, capture_output=True)
    Path("keys/partners/stranger.pem").unlink()  # nobody signed an agreement with them


def ask(job: dict[str, Any], vendor: str = "Ash", company: str = "carrier") -> dict[str, Any]:
    async def go() -> dict[str, Any]:
        app = repairer.build(vendor, "http://partner/")
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://partner") as http:
            return await carrier.ask_bid(vendor, "http://partner", job, http, company)
    return asyncio.run(go())


def test_a_known_company_gets_a_bid() -> None:
    answer = ask(JOB)
    assert answer["bid"] == 1010 and answer["states"] == ["working", "completed"]


def test_an_unknown_company_is_refused() -> None:
    answer = ask(JOB, company="stranger")
    assert "bid" not in answer and "401" in answer["error"]


def test_a_stolen_name_does_not_help() -> None:
    shutil.copy("keys/stranger/private.pem", "keys/carrier/private.pem")
    assert "401" in ask(JOB)["error"]


def test_an_agent_may_ask_or_refuse() -> None:
    assert ask({"id": "J-2", "kind": "kitchen"})["states"] == ["input_required"]
    assert ask({**JOB, "kind": "roof"}, "Cedar")["states"] == ["working", "rejected"]
