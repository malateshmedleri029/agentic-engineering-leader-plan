from collections.abc import Callable

from fde_lab.fast_memory import DESIGNS, Cache, OwnStore, SharedStore, context, run
from fde_lab.similar import Answers


def counter() -> tuple[list[str], Callable[[], str]]:
    asked: list[str] = []

    def source() -> str:
        asked.append("x")
        return f"answer {len(asked)}"
    return asked, source


def says(tenant: str, version: str) -> Callable[[], str]:
    return lambda: f"{tenant} {version}"


def test_a_guideline_is_reused_and_a_policy_never() -> None:
    cache = Cache(OwnStore())
    asked, source = counter()
    assert cache.read("guideline", "north", "v1", "roof", source) == cache.read("guideline", "north", "v1", "roof", source)
    assert len(asked) == 1
    for kind in ("policy", "price", "something new"):
        cache.read(kind, "north", "v1", "P-1", source)
        cache.read(kind, "north", "v1", "P-1", source)
    assert len(asked) == 7


def test_customers_and_versions_never_mix() -> None:
    cache = Cache(OwnStore())
    seen = {cache.read("guideline", t, v, "roof", says(t, v))
            for t in ("north", "south") for v in ("v1", "v2")}
    assert len(seen) == 4


def test_facts_expire() -> None:
    now = 0.0
    cache = Cache(OwnStore(lambda: now))
    asked, source = counter()
    cache.read("memory", "north", "", "dana", source)
    now = 301
    cache.read("memory", "north", "", "dana", source)
    assert len(asked) == 2


def test_a_broken_cache_does_not_break_the_answer() -> None:
    cache = Cache(SharedStore("redis://localhost:1/0"))
    assert cache.read("guideline", "north", "v1", "roof", lambda: "fresh") == "fresh"


def test_the_safe_design_is_fast_and_never_old() -> None:
    first, best, careless = run(DESIGNS[0]), run(DESIGNS[4]), run(DESIGNS[5])
    assert best["middle"] < first["middle"] * 0.6
    assert best["old"] == 0
    assert careless["old"] > 0


def test_the_model_reads_only_the_last_turns() -> None:
    text = context("Notes.", ["Likes email."], [f"turn {n}" for n in range(50)])
    assert "turn 49" in text and "turn 45" not in text


def test_similar_questions() -> None:
    a = Answers()
    a.save("north", "Do we insure bakeries with wooden floors?", "Yes, with a survey.")
    a.save("north", "Does policy P-100 cover flood?", "Yes.")
    assert a.find("north", "Do we insure bakeries with wooden floors, please?")
    assert a.find("south", "Do we insure bakeries with wooden floors?") is None
    assert a.find("north", "Do we never insure bakeries with wooden floors?") is None
    assert a.find("north", "Does policy P-200 cover flood?") is None
