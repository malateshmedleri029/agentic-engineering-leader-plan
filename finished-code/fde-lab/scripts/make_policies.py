import csv
import random
from pathlib import Path

random.seed(7)
Path("data/policies").mkdir(parents=True, exist_ok=True)
Path("data/losses").mkdir(parents=True, exist_ok=True)
states, kinds = ["NC", "FL", "TX", "NY", "CA"], ["flood", "fire", "wind", "theft"]
with open("data/policies/policies.csv", "w", newline="") as p, open("data/losses/losses.csv", "w", newline="") as q:
    policies, losses = csv.writer(p), csv.writer(q)
    for i in range(5000):
        premium = random.randint(400, 6000)
        policies.writerow([f"P-{i:05}", random.choice(states), random.choice(kinds), premium])
        if random.random() < 0.12:
            losses.writerow([f"P-{i:05}", f"2026-{random.randint(1, 12):02}-15", random.randint(500, 40000)])
print("done")
