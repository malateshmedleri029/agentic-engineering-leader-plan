"""Make an agent feel fast. Pretend services with realistic delays, so that you can measure for free."""
import asyncio
import random
import sys
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

SCALE = 0.05  # the clock runs 20 times faster than real life. The report shows real seconds.


@dataclass
class World:
    """Slow things outside our code. One call in twenty is four times slower, as in real life."""
    rng: random.Random
    calls: int = 0
    saved: dict[str, tuple[float, str]] = field(default_factory=dict)

    async def wait(self, seconds: float) -> None:
        self.calls += 1
        await asyncio.sleep(seconds * SCALE * (4 if self.rng.random() < 0.05 else 1) * self.rng.uniform(0.9, 1.1))

    async def look_up(self, what: str, seconds: float) -> str:
        await self.wait(seconds)
        return f"facts about {what}"


LOOKUPS = {"policy": 0.3, "guidelines": 0.5, "past claims": 0.6}
Look = Callable[[World, str, float], Awaitable[str]]


async def plain(world: World, what: str, seconds: float) -> str:
    return await world.look_up(what, seconds)


async def remembered(world: World, what: str, seconds: float, max_age: float = 60) -> str:
    """Guidelines change rarely, so we may reuse them for a minute. A policy or a decision must always be fresh."""
    if what != "guidelines":
        return await hedged(world, what, seconds)
    at, value = world.saved.get(what, (-1e9, ""))
    if time.monotonic() - at < max_age * SCALE:
        return value
    value = await hedged(world, what, seconds)
    world.saved[what] = (time.monotonic(), value)
    return value


async def hedged(world: World, what: str, seconds: float) -> str:
    """If an answer is late, ask a second time and take the first one back. Only for reading, never for paying."""
    first = asyncio.create_task(world.look_up(what, seconds))
    done, _ = await asyncio.wait({first}, timeout=seconds * 1.3 * SCALE)
    if done:
        return first.result()
    second = asyncio.create_task(world.look_up(what, seconds))
    done, late = await asyncio.wait({first, second}, return_when=asyncio.FIRST_COMPLETED)
    for task in late:
        task.cancel()
    return done.pop().result()


@dataclass(frozen=True)
class Design:
    name: str
    together: bool = False  # ask for independent facts at the same time
    words: int = 200  # how much the model writes
    stream: bool = False  # show words as they come
    look: Look = plain


DESIGNS = [Design("1 as first written"), Design("2 lookups together", True), Design("3 and a short answer", True, 60),
           Design("4 and show words early", True, 60, True), Design("5 and guard the slow ones", True, 60, True, remembered)]


async def handle(world: World, design: Design) -> tuple[float, float]:
    """One request. Returns the seconds until the person sees something, and until all is done."""
    began = time.perf_counter()
    if design.together:
        await asyncio.gather(*(design.look(world, what, s) for what, s in LOOKUPS.items()))
    else:
        for what, seconds in LOOKUPS.items():
            await design.look(world, what, seconds)
    await world.wait(0.5)  # the model reads
    first = time.perf_counter() - began
    await world.wait(design.words * 0.012)  # the model writes, word by word
    done = time.perf_counter() - began
    return (first if design.stream else done) / SCALE, done / SCALE


def percentile(values: list[float], share: float) -> float:
    return sorted(values)[min(len(values) - 1, int(len(values) * share))]


async def measure(design: Design, count: int = 60, seed: int = 9) -> tuple[list[float], list[float], float]:
    world = World(random.Random(seed))
    results = [await handle(world, design) for _ in range(count)]
    return [r[0] for r in results], [r[1] for r in results], world.calls / count


async def main(limit: float | None) -> None:
    print(f"{'design':28}{'sees something':>16}{'done':>8}{'slowest 5%':>12}{'calls':>7}")
    slow = 0.0
    for design in DESIGNS:
        first, done, calls = await measure(design)
        slow = percentile(done, 0.95)
        print(f"{design.name:28}{percentile(first, .5):>14.1f} s{percentile(done, .5):>6.1f} s{slow:>10.1f} s{calls:>7.1f}")
    if limit and slow > limit:
        sys.exit(f"BLOCKED: the slowest 5% take {slow:.1f} s, and we promised {limit} s")


if __name__ == "__main__":
    asyncio.run(main(float(sys.argv[2]) if "--gate" in sys.argv else None))
