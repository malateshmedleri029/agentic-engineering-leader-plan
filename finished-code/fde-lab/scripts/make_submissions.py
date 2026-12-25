import json
from pathlib import Path

base = "Please quote {n} at {a}. {s} sq ft {c} building, insured value {v} dollars. {l} losses in 5 years. {x}"
rows = [
    ("Oak Mill", "1 Main St, Dayton", 8000, "brick", 900000, 0, "Sprinklers fitted. River 5 miles away.", "refer", "Within"),
    ("Pine Foods", "22 Lake Ave, Erie", 12000, "steel", 1500000, 1, "Sprinklers fitted.", "refer", "Within"),
    ("Elm Print", "9 Hill Rd, Troy", 5000, "wood", 1200000, 2, "Sprinklers fitted.", "refer", "Within"),
    ("Ash Tools", "4 Bay St, Mobile", 18000, "concrete", 1900000, 0, "No sprinklers.", "refer", "Within"),
    ("Big Box", "77 Dock Rd, Tampa", 45000, "steel", 5000000, 0, "No sprinklers.", "decline", "G-12"),
    ("Cedar Homes", "5 Park Ln, Boise", 9000, "wood frame", 3500000, 0, "Sprinklers fitted.", "refer", "G-15"),
    ("Mill Cafe", "3 Water St, Dayton", 2500, "brick", 400000, 1, "The river is 0.4 miles away.", "refer", "G-21"),
]
out = []
for n, a, s, c, v, losses, x, route, reason in rows:
    out.append({"email": base.format(n=n, a=a, s=s, c=c, v=v, l=losses, x=x), "route": route, "reason": reason})
out += [
    {"email": "Quote Fir Gym, 9000 sq ft, brick, value 800000 dollars, no losses in 5 years.",
     "route": "ask_broker", "reason": "address"},
    {"email": "Please quote Yew Books at 8 Elm St, Provo. Brick, 3000 sq ft, no losses in 5 years.",
     "route": "ask_broker", "reason": "insured_value"},
    {"email": "Can you help with Bay Motors at 6 Pier Rd, Ocala? Steel, 7000 sq ft, worth 950000 dollars.",
     "route": "ask_broker", "reason": "losses_5yr"},
]
Path("data").mkdir(exist_ok=True)
Path("data/submissions.json").write_text(json.dumps(out, indent=2))
print(f"wrote {len(out)} submissions")
