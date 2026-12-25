import csv
import json
import random
from pathlib import Path

rng, folder = random.Random(), Path("data/timed")
folder.mkdir(parents=True, exist_ok=True)
policies = [{"id": f"P-{i}", "state": rng.choice(["NC", "FL", "TX"]), "premium": rng.randrange(500, 9000)} for i in range(200)]
total: dict[str, float] = {}
with (folder / "claims.csv").open("w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["claim", "policy", "amount", "date"])
    for i in range(500):
        p, amount = rng.choice(policies), rng.randrange(100, 20_000)
        text = [f"{amount}", f"${amount:,}", f" {amount}.00 "][i % 3]
        policy = [p["id"], str(p["id"]).lower(), f" {p['id']}"][i % 3]
        when = [f"2027-0{1 + i % 9}-1{i % 10}", f"0{1 + i % 9}/1{i % 10}/2027"][i % 2]
        writer.writerow([f"C-{i}", policy, text, when])
        if i % 25 == 0:
            writer.writerow([f"C-{i}", policy, text, when])  # the same claim, twice
        total[str(p["state"])] = total.get(str(p["state"]), 0) + amount
    writer.writerow(["C-999", "P-9999", "100", "2027-01-01"])  # a policy that doesn't exist
(folder / "policies.json").write_text(json.dumps(policies))
(folder / "answer.txt").write_text(json.dumps(dict(sorted(total.items()))))
print("Task: total claim amount for each state. Count each claim once, and report claims that have no policy.")
print("Files: data/timed/claims.csv and data/timed/policies.json. Don't open answer.txt until you finish.")
