import os
import random
import subprocess
import sys
import tempfile

from fde_lab.durable import STEPS, Outside

safe, rng, twice, wrong = "unsafe" not in sys.argv, random.Random(4), 0, 0
for number in range(10):
    where = f"{rng.choice(['before', 'after'])} {rng.choice(STEPS)}"
    with tempfile.TemporaryDirectory() as folder:
        command = [sys.executable, "-m", "fde_lab.durable", folder, *([] if safe else ["unsafe"])]
        first = subprocess.run(command, env={**os.environ, "CRASH_AT": where}, capture_output=True, text=True, check=False)
        subprocess.run(command, check=True, capture_output=True)  # start again: it goes on from the journal
        effects = Outside(f"{folder}/world.db").all()
    extra = len(effects) - len(set(effects))
    twice, wrong = twice + extra, wrong + (list(dict.fromkeys(effects)) != STEPS)
    print(f"{number + 1:2} {first.stdout.strip():32} effects {len(effects)}  {'TWICE: ' + str(sorted({e for e in effects if effects.count(e) > 1})) if extra else 'ok'}")
print(f"done twice: {twice}   wrong end state: {wrong}")
