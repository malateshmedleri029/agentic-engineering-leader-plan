import json
from pathlib import Path

import pytest

from fde_lab import tracing


def test_a_trace_survives_the_journey(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tracing, "FILE", tmp_path / "spans.jsonl")
    tracing.start("test")
    with tracing.step("claim"):
        travelling = tracing.headers()
    with tracing.from_headers(travelling), tracing.step("bid", "tool"):
        pass
    claim, bid = (json.loads(line) for line in tracing.FILE.read_text().splitlines())
    assert bid["trace"] == claim["trace"] and bid["parent"] == claim["id"]
    assert "slowest step" in tracing.tree()


def test_unknown_kinds_are_refused() -> None:
    with pytest.raises(ValueError), tracing.step("x", "stuff"):
        pass
