import re
import sys
from collections import Counter
from pathlib import Path

for name in sys.argv[1:]:
    labels = Counter(re.findall(r"^Label: (\w+)", Path(f"data/team-{name}.md").read_text(), re.MULTILINE))
    print(f"\n{name}: {sum(labels.values())} failures in 30 runs")
    for family in ("design", "misalignment", "verification"):
        print(f"  {family:14}{'#' * labels[family]} {labels[family]}")
