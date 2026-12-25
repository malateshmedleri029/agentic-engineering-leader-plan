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
    }
