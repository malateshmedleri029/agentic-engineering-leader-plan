import random
from pathlib import Path

from fde_lab.uw_agent import triage

random.seed(8)
OPEN = ["Please quote {n} at {a}.", "New risk for you: {n}, {a}.", "Hi, urgent! {n} at {a} needs cover by Friday."]
FACTS = [" {s} sq ft, {c}, insured value ${v}.", " It is a {c} building of {s} square feet, worth {v} dollars.",
         " About {m} square metres, {c}, value {v} dollars."]
LOSS = [" No losses in five years.", " {l} losses in five years.", "", " A few small losses, nothing serious."]
MORE = [" Sprinklers fitted.", " No sprinklers.", " It sits right beside the river.", " The river is 0.6 miles away.", ""]
OTHER = ["Can we move our lunch to Tuesday?", "Please find our invoice attached.", "What is the status of claim C-1001?"]
lines = []
for i in range(40):
    s = random.choice([3000, 9000, 18000, 26000, 40000])
    email = OTHER[i % 3] if i % 13 == 12 else (
        random.choice(OPEN) + random.choice(FACTS) + random.choice(LOSS) + random.choice(MORE)).format(
        n=f"Company {i}", a=f"{i + 1} Mill Road, Dayton", s=s, m=round(s * 0.093), c=random.choice(["brick", "wood frame", "steel"]),
        v=random.choice([400000, 1500000, 3200000]), l=random.randint(1, 5))
    trace = triage(email)
    lines += [f"## {i + 1}. Route: {trace.route}", "", f"Email: {email}", ""]
    lines += [f"- {c['name']} {c['input']}" for c in trace.calls] + ["", f"Note: {trace.note}", "", "What went wrong: ", ""]
    print(i + 1, trace.route)
Path("data/traces.md").write_text("\n".join(lines))
