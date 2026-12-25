import os

import pytest

from fde_lab.store import by_meaning


@pytest.mark.skipif("RUN_DB_TESTS" not in os.environ, reason="needs the database and AWS")
def test_north_never_sees_south() -> None:
    rows = by_meaning("Company 4 losses and policy P-400", "north", 50)
    assert rows
    assert not [r for r in rows if "Company 4" in r[2] or "P-400" in r[2]]
