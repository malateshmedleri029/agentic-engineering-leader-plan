import asyncio
import random

from fde_lab.speed import DESIGNS, World, hedged, measure, percentile, remembered


def middle(number: int) -> float:
    return percentile(asyncio.run(measure(DESIGNS[number], 15))[1], 0.5)


def test_asking_together_is_faster() -> None:
    assert middle(1) < middle(0) * 0.9


def test_showing_words_early_helps_the_person() -> None:
    first, done, _ = asyncio.run(measure(DESIGNS[3], 15))
    assert percentile(first, 0.5) < percentile(done, 0.5) * 0.8


def test_only_guidelines_are_reused() -> None:
    async def twice(what: str) -> int:
        world = World(random.Random(1))
        await remembered(world, what, 0.01)
        before = world.calls
        await remembered(world, what, 0.01)
        return world.calls - before
    assert asyncio.run(twice("guidelines")) == 0
    assert asyncio.run(twice("policy")) >= 1


def test_a_late_answer_gets_a_second_try() -> None:
    class Slow(World):
        async def look_up(self, what: str, seconds: float) -> str:
            self.calls += 1
            await asyncio.sleep(1 if self.calls == 1 else 0.001)
            return f"answer {self.calls}"
    assert asyncio.run(hedged(Slow(random.Random(1)), "policy", 0.1)) == "answer 2"
