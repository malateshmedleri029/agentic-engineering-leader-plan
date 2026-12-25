from fde_lab.answer import NOT_FOUND, check

ROWS = [(7, "policy-1.pdf", "Flood is covered."), (9, "policy-1.pdf", "Report a loss within 10 days.")]


def test_good_answer() -> None:
    assert check("Flood is covered [7]. Report within 10 days [9].", ROWS).problems == []


def test_invented_source() -> None:
    assert check("Flood is covered [99].", ROWS).problems == ["source 99 was not retrieved"]


def test_sentence_without_source() -> None:
    assert check("Flood is covered [7]. Theft is too.", ROWS).problems == ["no source: Theft is too."]


def test_refusal_needs_no_source() -> None:
    assert check(NOT_FOUND, ROWS).problems == []
