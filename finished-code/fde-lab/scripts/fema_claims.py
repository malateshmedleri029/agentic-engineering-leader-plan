import json
import statistics
import sys
from collections import Counter
from pathlib import Path

import httpx

state, year, month = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
start, end = f"{year}-{month:02}-01", f"{year + month // 12}-{month % 12 + 1:02}-01"
url = "https://www.fema.gov/api/open/v3/NfipClaims"
rows: list[dict[str, object]] = []
while len(rows) < 20_000:
    page = httpx.get(url, timeout=60, params={
        "$filter": f"state eq '{state}' and dateOfLoss ge '{start}' and dateOfLoss lt '{end}'",
        "$select": "dateOfLoss,reportedZipCode,amountPaidOnBuildingClaim,amountPaidOnContentsClaim", "$top": 1000, "$skip": len(rows)})
    page.raise_for_status()
    found = page.json()["NfipClaims"]
    rows += found
    if len(found) < 1000:
        break
Path("data").mkdir(exist_ok=True)
Path("data/fema.json").write_text(json.dumps(rows))
if not rows:
    sys.exit("No claims for that month. Check the date of your event.")
paid = [float(r["amountPaidOnBuildingClaim"] or 0) + float(r["amountPaidOnContentsClaim"] or 0) for r in rows]  # type: ignore[arg-type]
days = Counter(str(r["dateOfLoss"])[:10] for r in rows)
print(f"{len(rows)} claims, {sum(paid):,.0f} dollars paid, median {statistics.median(paid):,.0f}")
print("Busiest days:", days.most_common(3))
