from fde_lab.slo import DAY, GOALS, alert, simulate

START = 2 * DAY


def first(share: float) -> tuple[int, str]:
    tasks = simulate(broken_from=START, broken=share)
    return next(((now - START, said) for now in range(START, 3 * DAY, 5) if (said := alert(tasks, GOALS[0], now))), (-1, ""))


def test_a_large_fault_wakes_someone_fast() -> None:
    minutes, said = first(0.5)
    assert said.startswith("FAST") and 0 < minutes <= 60


def test_a_small_fault_becomes_a_ticket() -> None:
    minutes, said = first(0.12)
    assert said.startswith("SLOW") and minutes > 60


def test_a_normal_day_is_quiet() -> None:
    tasks = simulate()
    assert not any(alert(tasks, goal, now) for goal in GOALS for now in range(DAY, 3 * DAY, 5))
