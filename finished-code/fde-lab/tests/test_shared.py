from pathlib import Path

import pytest

from fde_lab.shared import Conflict, connect, read, trial, write_checked


def test_nothing_is_lost_with_the_check(tmp_path: Path) -> None:
    assert trial("checked", str(tmp_path / "a.db"))[0] == 0


def test_owners_never_need_to_retry(tmp_path: Path) -> None:
    assert trial("owned", str(tmp_path / "b.db")) == (0, 0)


def test_an_old_version_is_refused(tmp_path: Path) -> None:
    db = connect(str(tmp_path / "c.db"))
    db.execute("INSERT INTO files VALUES ('C-9', 1, '{}')")
    version, _ = read(db, "C-9")
    write_checked(db, "C-9", {"by": "first"}, version)
    with pytest.raises(Conflict):
        write_checked(db, "C-9", {"by": "second"}, version)
    assert read(db, "C-9") == (2, {"by": "first"})
