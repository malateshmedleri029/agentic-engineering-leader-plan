from fde_lab.surge import by_need, by_value, make, replay, wait


def test_nothing_is_lost_even_when_much_fails() -> None:
    result = replay(make(300), by_need, fail=0.4)
    assert result.lost == [] and result.to_person > 0


def test_need_comes_before_money() -> None:
    def medical(rule: object) -> float:
        done = replay(make(), rule).claims  # type: ignore[arg-type]
        return wait([c for c in done if "medical" in c.needs])[1]
    assert medical(by_need) < medical(by_value)


def test_nobody_waits_for_ever() -> None:
    done = replay(make(), by_need).claims
    assert max(c.contacted - c.arrives for c in done) < 48
