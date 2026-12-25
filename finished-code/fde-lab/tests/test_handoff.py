import pytest
from pydantic import ValidationError

from fde_lab.handoff import Handoff, lost, make_facts

GOOD = {"goal": "Help this family", "facts": make_facts(1), "limits": ["Never deny"], "tried": [], "done_when": "Adjuster can decide"}


@pytest.mark.parametrize("field", ["goal", "facts", "limits", "tried", "done_when"])
def test_a_missing_field_is_refused(field: str) -> None:
    with pytest.raises(ValidationError):
        Handoff.model_validate({k: v for k, v in GOOD.items() if k != field})


def test_empty_facts_are_refused() -> None:
    with pytest.raises(ValidationError):
        Handoff.model_validate({**GOOD, "facts": []})


def test_lost_finds_a_gap() -> None:
    assert lost(make_facts(1), "nothing here") == [f.name for f in make_facts(1)]
