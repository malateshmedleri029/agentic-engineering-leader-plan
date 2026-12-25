import re
import sqlite3
import sys
from datetime import UTC, datetime
from typing import Any

from fde_lab.audit import Audit
from fde_lab.claimfile import ClaimFile
from fde_lab.team import SAMPLE, Documents, process

NEEDS = {"medical": r"oxygen|insulin|wheelchair|dialysis|pregnan", "unsafe": r"no roof|collapsed|gas smell|no power|unsafe",
         "children": r"child|baby|infant|toddler"}


def needs(report: str) -> list[str]:
    return [name for name, words in NEEDS.items() if re.search(words, report, re.IGNORECASE)]


def memo(file: ClaimFile) -> str:
    """Built by code, so each line comes from the file and shows its source."""
    lines = [f"# Decision memo for claim {file.claim_id}", f"Status: {file.status.replace('_', ' ')}", "", "## Needs",
             *([f"- {need} [report]" for need in needs(file.report)] or ["- none mentioned [report]"]), "", "## Facts",
             *[f"- {f.name}: {f.value} [{f.source}]" for f in file.facts]]
    if file.coverage:
        lines += ["", "## Cover", f"- {file.coverage.covered}: \"{file.coverage.clause}\" [policy]"]
    if file.damage:
        lines += ["", "## Damage", f"- {file.damage.estimate:,.0f} dollars [{file.damage.source}]"]
    lines += ["", "## For the adjuster", *[f"- {reason}" for reason in file.why], "", "Decision by: ____________________"]
    return "\n".join(lines)


class Network:
    def __init__(self, path: str = "data/network.db", audit: Audit | None = None) -> None:
        self.db = sqlite3.connect(path)
        self.audit = audit or Audit()
        self.db.execute("""CREATE TABLE IF NOT EXISTS claims (id TEXT PRIMARY KEY, event TEXT, happened TEXT, known TEXT,
                           needs INTEGER, status TEXT, estimate REAL, body TEXT)""")

    def handle(self, claim_id: str, docs: Documents, event: str = "", happened: str = "", client: Any = None) -> ClaimFile:
        file = process(claim_id, docs, client)
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO claims VALUES (?,?,?,?,?,?,?,?)", (
                claim_id, event, happened, datetime.now(UTC).isoformat(timespec="seconds"), len(needs(docs.report)), file.status,
                file.damage.estimate if file.damage else None, file.model_dump_json()))
        self.audit.add(claim_id, "claims-team", "prepared the file", [f.source for f in file.facts] or ["none"], "claims-rules-v3",
                       file.status, [file.fact("name")])
        return file


if __name__ == "__main__":
    flood = SAMPLE.model_copy(update={"policy": SAMPLE.policy.replace("do not cover", "cover")}) if "covered" in sys.argv else SAMPLE
    print(memo(Network().handle("C-1", flood)))
