import sys

from fde_lab.approvals import Desk

desk = Desk()
if sys.argv[1:] == ["demo"]:
    print(desk.propose("damage-agent", {"do": "pay", "to": "Dry Fast Ltd", "dollars": 1200, "claim": "C-1"},
                       ["Repair report: dry the basement, 1200 dollars", "Policy: burst pipes are covered"]))
    sys.exit()
item = desk.show(sys.argv[1])
print("The agent wants to do exactly this:")
for key, value in item["action"].items():
    print(f"   {key}: {value}")
print("Evidence:", *[f"   - {line}" for line in item["evidence"]], sep="\n")
print("If you say no, the claim goes to an adjuster. Nobody is paid.")
answer = input("Type yes, no, or a new amount: ").strip()
reason = input("Why? ")
edited = {**item["action"], "dollars": int(answer)} if answer.isdigit() else None
desk.decide(sys.argv[1], input("Your name: "), answer == "yes" or bool(edited), reason, edited)
print("Recorded.")
