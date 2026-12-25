import shutil
import sys
from pathlib import Path

GOOD = '''def deductible(limit, percent):
    return limit * percent / 100


def days_open(start, end):
    return (end - start).days


def largest(claims, count):
    return sorted(claims, key=lambda c: c["amount"], reverse=True)[:count]


def total(claims):
    return sum(c["amount"] for c in claims if c["state"] != "void")


def average(claims):
    return total(claims) / len([c for c in claims if c["state"] != "void"]) if claims else 0


def is_late(days, limit=30):
    return days > limit


def clean_id(text):
    return text.strip().upper()


def split_name(full):
    first, _, last = full.strip().rpartition(" ")
    return first, last


def add_note(note, notes=None):
    return [*(notes or []), note]


def pages(count, size):
    return (count + size - 1) // size
'''
TESTS = '''from datetime import date

from claims import *

CLAIMS = [{"amount": 5, "state": "open"}, {"amount": 9, "state": "void"}, {"amount": 7, "state": "paid"}]


def test_deductible(): assert deductible(200_000, 2) == 4000
def test_days_open(): assert days_open(date(2027, 1, 1), date(2027, 1, 31)) == 30
def test_largest(): assert [c["amount"] for c in largest(CLAIMS, 2)] == [9, 7]
def test_total(): assert total(CLAIMS) == 12
def test_average(): assert average(CLAIMS) == 6 and average([]) == 0
def test_is_late(): assert is_late(31) and not is_late(30)
def test_clean_id(): assert clean_id(" p-100 ") == "P-100"
def test_split_name(): assert split_name("Ana Maria Ruiz") == ("Ana Maria", "Ruiz")
def test_add_note(): assert add_note("b", ["a"]) == ["a", "b"] and add_note("x") == ["x"] and add_note("y") == ["y"]
def test_pages(): assert [pages(n, 10) for n in (0, 10, 11)] == [0, 1, 2]
'''
BUGS = [("percent / 100", "percent"), ("(end - start).days", "(end - start).seconds"), ("reverse=True", "reverse=False"), ('if c["state"] != "void")', ")"),
        ("/ len([c for c in claims if c[\"state\"] != \"void\"])", "/ len(claims)"), ("days > limit", "days >= limit"), ("text.strip().upper()", "text.upper()"),
        ("rpartition", "partition"), ("notes=None):\n    return [*(notes or []), note]", "notes=[]):\n    notes.append(note)\n    return notes"), ("(count + size - 1) // size", "count // size + 1")]


def make(folder: Path) -> list[Path]:
    shutil.rmtree(folder, ignore_errors=True)
    out = []
    for number, (right, wrong) in enumerate(BUGS, 1):
        assert GOOD.count(right) == 1, right
        project = folder / f"bug{number:02}"
        project.mkdir(parents=True)
        (project / "claims.py").write_text(GOOD.replace(right, wrong))
        (project / "test_claims.py").write_text(TESTS)
        out.append(project)
    return out


if __name__ == "__main__":
    from fde_lab.mini_coder import repair
    fixed = 0
    for project in make(Path("data/toy")):
        result = repair(project, box="nobox" not in sys.argv)
        fixed += result["fixed"]
        print(f"{project.name} {'fixed' if result['fixed'] else 'NOT FIXED':10} {result['steps']:2} steps  {result['tokens']:6,} tokens  {result['answer'][:90]!r}", flush=True)
    print(f"{fixed} of {len(BUGS)}")
