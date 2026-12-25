import pytest
from pydantic import ValidationError

from fde_lab.claimfile import ClaimFile, Damage

FILE = {"claim_id": "C-1", "report": "Water in the basement."}


def test_only_the_owner_may_write() -> None:
    file = ClaimFile(**FILE)
    file.write("damage", "damage", Damage(estimate=4200, source="photo report"))
    with pytest.raises(PermissionError):
        file.write("communication", "damage", Damage(estimate=1, source="none"))
    assert file.history == ["damage wrote damage"]


def test_no_agent_can_deny() -> None:
    with pytest.raises(ValidationError):
        ClaimFile(**FILE).write("supervisor", "status", "denied")
