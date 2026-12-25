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
    assert errors == ["C-1001 amount: Input should be greater than 0"]
