import importlib.util
from pathlib import Path

import pytest

from fde_lab.mini_coder import Workshop

spec = importlib.util.spec_from_file_location("toy_bugs", "scripts/toy_bugs.py")
assert spec and spec.loader
toy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(toy)


@pytest.fixture
def shops(tmp_path: Path) -> list[Workshop]:
    return [Workshop(p, box=False) for p in toy.make(tmp_path / "toy")]


def test_every_bug_fails_and_can_be_repaired(shops: list[Workshop]) -> None:
    for shop, (right, wrong) in zip(shops, toy.BUGS):
        assert not shop.run_tests()["passed"], wrong
        text = shop.path("claims.py").read_text()
        shop.path("claims.py").write_text(toy.GOOD if text.count(wrong) != 1 else text.replace(wrong, right))
        assert shop.run_tests()["passed"], right


def test_the_walls_hold(shops: list[Workshop]) -> None:
    shop = shops[0]
    with pytest.raises(PermissionError, match="tests"):
        shop.edit_file("test_claims.py", "4000", "400000")
    with pytest.raises(PermissionError, match="inside"):
        shop.read_file("../../../../etc/passwd")
    with pytest.raises(SyntaxError):
        shop.edit_file("claims.py", "def pages(count, size):", "def pages(count, size)")


def test_an_unclear_edit_is_explained(shops: list[Workshop]) -> None:
    with pytest.raises(ValueError, match="exactly once"):
        shops[0].edit_file("claims.py", "return", "yield")
