import asyncio
import random
import sqlite3
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from fde_lab.carrier import VENDORS, all_bids
from fde_lab.durable import Journal, Outside
from fde_lab.market import award
from fde_lab.repairer import price
from fde_lab.saga import Bank, repair_job, run_saga

Job = dict[str, Any]
Bidders = Callable[[Job], list[dict[str, Any]]]
APPROVE_ABOVE = 3000


def here(job: Job) -> list[dict[str, Any]]:
    """The same repairers without a network, for tests."""
    return [{"vendor": v, "job": job["id"], "bid": price(v, job)} for v in VENDORS if not (v == "Cedar" and job["kind"] == "roof")]


def over_a2a(job: Job) -> list[dict[str, Any]]:
    return asyncio.run(all_bids(job))


class Market:
    def __init__(self, folder: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        self.folder, self.journal = folder, Journal(str(folder / "journal.db"))
        self.db = sqlite3.connect(folder / "market.db", check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS bids (job TEXT, vendor TEXT, bid INTEGER, PRIMARY KEY (job, vendor))")
        self.db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, kind TEXT, vendor TEXT, price INTEGER, state TEXT)")

    def tell(self, job: Job, vendor: str, dollars: int, state: str) -> str:
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO jobs VALUES (?,?,?,?,?)", (job["id"], job["kind"], vendor, dollars, state))
        return state

    def place(self, job: Job, bidders: Bidders, approved: Callable[[int], bool], fail: str = "") -> str:
        """Bids, award, approval, then a chain of steps that can be undone."""
        answers = self.journal.step(job["id"], "bids", lambda key: bidders(job))
        bids = {a["vendor"]: float(a["bid"]) for a in answers if "bid" in a}
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO bids VALUES (?,?,?)", [(job["id"], v, round(b)) for v, b in bids.items()])
        if len(bids) < 2:
            return self.tell(job, "", 0, "too few bids: a person must choose")
        winner, paid = award(bids, "second price")
        dollars = round(paid)
        if dollars > APPROVE_ABOVE and not self.journal.step(job["id"], "approval", lambda key: approved(dollars)):
            return self.tell(job, winner, dollars, "not approved")
        world = Outside(str(self.folder / f"{job['id']}.db"))
        return self.tell(job, winner, dollars, run_saga(job["id"], repair_job(world, fail, dollars), self.journal))

    def seen_by(self, company: str) -> list[dict[str, Any]]:
        """The rule is in the query. A repairer sees its own bids, and only the jobs that it won."""
        if company == "carrier":
            rows = self.db.execute("SELECT id, kind, vendor, price, state FROM jobs ORDER BY id")
            return [dict(zip(("job", "kind", "vendor", "price", "state"), row)) for row in rows]
        rows = self.db.execute("""SELECT b.job, b.bid, CASE WHEN j.vendor = b.vendor THEN 'won' ELSE 'not chosen' END,
            CASE WHEN j.vendor = b.vendor THEN j.price END, CASE WHEN j.vendor = b.vendor THEN j.state END
            FROM bids b JOIN jobs j ON j.id = b.job WHERE b.vendor = ? ORDER BY b.job""", (company,))
        return [dict(zip(("job", "my_bid", "result", "price", "state"), row)) for row in rows]


def twenty_jobs() -> list[tuple[Job, str]]:
    rng, failures = random.Random(20), {4: "parts", 11: "rest", 16: "deposit"}
    return [({"id": f"J-{i:02}", "kind": rng.choice(["kitchen", "roof", "basement"]), "hours": rng.randrange(5, 45)}, failures.get(i, ""))
            for i in range(1, 21)]


if __name__ == "__main__":
    market = Market(Path("data/market"))
    for job, fail in twenty_jobs():
        print(job["id"], f"{job['kind']:9}", market.place(job, over_a2a if "a2a" in sys.argv else here, lambda dollars: dollars < 4500, fail))
    total: dict[str, int] = {}
    for job, _ in twenty_jobs():
        for who, amount in Bank(Outside(str(market.folder / f"{job['id']}.db"))).balances().items():
            total[who] = total.get(who, 0) + amount
    paid = sum(row["price"] for row in market.seen_by("carrier") if row["state"] == "finished")
    print(f"\nMoney: {total}. Finished jobs should cost {paid}. Match: {total.get('repairer', 0) == paid}")
