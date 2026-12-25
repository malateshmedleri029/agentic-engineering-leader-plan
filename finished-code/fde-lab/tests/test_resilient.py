from fde_lab.resilient import Breaker, Overloaded, answer


def fails() -> str:
    raise Overloaded("down")


def test_people_always_get_an_answer() -> None:
    out = answer(fails, lambda: "ask_broker", Breaker(), sleep=lambda s: None)
    assert out["mode"] == "simple" and "a person will read it" in out["note"]


def test_the_breaker_stops_asking_and_then_tries_again() -> None:
    clock, asked = [0.0], []

    def down() -> str:
        asked.append(1)
        return fails()

    breaker = Breaker(limit=3, rest=10, now=lambda: clock[0])
    for _ in range(20):
        answer(down, lambda: "simple", breaker, sleep=lambda s: None)
    assert len(asked) == 3
    clock[0] = 11
    assert answer(lambda: "refer", lambda: "simple", breaker, sleep=lambda s: None)["mode"] == "full"
    assert breaker.failures == 0


def test_one_short_fault_is_hidden_by_a_retry() -> None:
    results = iter([Overloaded("busy"), "refer"])

    def flaky() -> str:
        item = next(results)
        if isinstance(item, Overloaded):
            raise item
        return str(item)

    assert answer(flaky, lambda: "simple", Breaker(), sleep=lambda s: None) == {"mode": "full", "result": "refer"}
