import json
from pathlib import Path

seeds = [
    ("C-2001", "Ana Ruiz", "ana@example.com", "flood", "2026-03-15", 4200, "My basement flooded"),
    ("C-2002", "Ben Cole", "ben@example.com", "fire", "2026-05-02", 18500, "A kitchen fire burned the cabinets"),
    ("C-2003", "Chi Tran", "chi@example.com", "wind", "2026-06-20", 7300, "Wind tore shingles off the roof"),
    ("C-2004", "Dee Park", "dee@example.com", "theft", "2026-01-09", 950, "Someone stole my bicycle"),
    ("C-2005", "Eli Stone", "eli@example.com", "flood", "2026-04-11", 12000, "The river came into the garage"),
]
styles = [
    "Hi, I'm {n} ({e}). {d} on {t}. Claim {i}. I think it costs about {a} dollars.",
    "Ref {i}\nName: {n}\nEmail: {e}\nDate of loss: {t}\nEstimate: {a} dollars\n{d}. Please help.",
]
rows = []
for number, seed in enumerate(seeds):
    i, n, e, kind, t, a, d = seed
    for style in styles:
        rows.append({
            "email": style.format(i=i, n=n, e=e, t=t, a=a, d=d),
            "expect": {"claim_id": i, "name": n, "email": e, "kind": kind, "loss_date": t, "amount": a},
        })
Path("data").mkdir(exist_ok=True)
Path("data/emails.json").write_text(json.dumps(rows, indent=2))
print(f"wrote {len(rows)} emails")
