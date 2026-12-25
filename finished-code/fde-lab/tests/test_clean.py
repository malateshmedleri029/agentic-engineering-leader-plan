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
    assert parse_date("12/28/2026") == parse_date("2026-12-28") == date(2026, 12, 28)
