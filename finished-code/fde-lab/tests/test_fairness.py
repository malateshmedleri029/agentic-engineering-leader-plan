from dataclasses import replace

from fde_lab.fairness import by_group, gap, make_claims, new_rule, old_rule, swap_test

PEOPLE = make_claims(1000)


def test_the_old_rule_is_caught() -> None:
    swaps = swap_test(old_rule, PEOPLE)
    assert swaps["town"] > 0.2 and swaps["way of writing"] > 0.1
    assert gap(by_group(old_rule, PEOPLE)) > 0.2


def test_the_town_and_the_words_never_matter() -> None:
    assert swap_test(new_rule, PEOPLE) == {"town": 0, "way of writing": 0}


def test_similar_people_get_similar_speed() -> None:
    assert gap(by_group(new_rule, PEOPLE, lambda c: not c.needs_check)) <= 0.05


def test_the_rule_still_does_its_job() -> None:
    risky = replace(PEOPLE[0], damage=8000, documents=0, earlier_claims=2)
    assert new_rule(risky) == "review"
