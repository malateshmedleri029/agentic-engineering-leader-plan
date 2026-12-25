import random
import time
from collections.abc import Callable
from typing import Any


class Overloaded(Exception):
    """The model service is busy or gone. Trying again may help."""


def with_retry(work: Callable[[], Any], tries: int = 4, base: float = 0.2, sleep: Callable[[float], None] = time.sleep) -> Any:
    """Wait longer after each failure, and for a random time, so that callers don't all come back together."""
    for attempt in range(tries):
        try:
            return work()
        except Overloaded:
            if attempt == tries - 1:
                raise
            sleep(random.uniform(0, base * 2 ** attempt))


class Breaker:
    """After several failures, stop asking for a while. It protects us, and it lets the other side recover."""
    def __init__(self, limit: int = 5, rest: float = 10, now: Callable[[], float] = time.monotonic) -> None:
        self.limit, self.rest, self.now = limit, rest, now
        self.failures, self.opened = 0, 0.0

    @property
    def open(self) -> bool:
        return self.failures >= self.limit and self.now() - self.opened < self.rest

    def call(self, work: Callable[[], Any]) -> Any:
        if self.open:
            raise Overloaded("resting")
        try:
            result = work()
        except Overloaded:
            self.failures += 1
            self.opened = self.now()
            raise
        self.failures = 0
        return result


def answer(main: Callable[[], Any], simple: Callable[[], Any], breaker: Breaker, sleep: Callable[[float], None] = time.sleep) -> dict[str, Any]:
    """The best answer that we can give right now, and an honest word on which one it is."""
    try:
        return {"mode": "full", "result": with_retry(lambda: breaker.call(main), tries=1 if breaker.failures else 3, sleep=sleep)}
    except Overloaded:
        return {"mode": "simple", "result": simple(), "note": "Our assistant is busy. We saved your email, and a person will read it today."}
