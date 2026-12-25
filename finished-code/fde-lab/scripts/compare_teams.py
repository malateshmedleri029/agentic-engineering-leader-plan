import sys

from fde_lab.topologies import make_cases, peers, supervisor, verdict

cases = make_cases(int(sys.argv[1]) if len(sys.argv) > 1 else 20)
print(f"{'design':12}{'estimate tool':>15}{'right':>8}{'tokens':>9}")
for design in (supervisor, peers):
    for broken in (False, True):
        right = tokens = 0
        for case in cases:
            try:
                text, used = design(case, broken)
            except Exception as exc:  # noqa: BLE001 - count a crash as a wrong answer
                text, used = f"crash: {exc}", 0
            right += verdict(text) == case.answer
            tokens += used
        print(f"{design.__name__:12}{'broken' if broken else 'works':>15}{right:>5}/{len(cases)}{tokens:>9}")
