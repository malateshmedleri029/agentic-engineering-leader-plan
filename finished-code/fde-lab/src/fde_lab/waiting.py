import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from fde_lab.approvals import Action, Desk, fingerprint

FILE = Path("data/waiting.json")


class Waiting:
    """Work that has stopped, and waits for a person. Nothing runs, and nothing is paid for, in between."""
    def __init__(self, desk: Desk, path: Path = FILE) -> None:
        self.desk, self.path = desk, path
        self.items: dict[str, dict[str, Any]] = json.loads(path.read_text()) if path.exists() else {}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.items, indent=1))

    def pause(self, question: str, agent: str, action: Action, facts: dict[str, Any], silence: str) -> str:
        """silence: what happens if nobody answers. It must be the safe choice."""
        number = self.desk.propose(agent, action, [f"{k}: {v}" for k, v in facts.items()])
        self.items[number] = {"question": question, "action": action, "facts": fingerprint(facts), "silence": silence,
                              "asked": self.desk.now(), "reminded": False, "ended": ""}
        self.save()
        return number

    def check(self, look_up: Callable[[Action], dict[str, Any]], do: Callable[[Action], Any]) -> list[str]:
        """Run this every few minutes. It reminds, resumes or gives up safely."""
        out = []
        for number, item in self.items.items():
            if item["ended"]:
                continue
            state = self.desk.show(number)["state"]
            age = (self.desk.now() - item["asked"]) / 3600
            if state == "expired":
                item["ended"] = f"no answer in time, so: {item['silence']}"
            elif state == "rejected":
                item["ended"] = "a person said no"
            elif state == "approved":
                if fingerprint(look_up(item["action"])) != item["facts"]:
                    item["ended"] = "the facts changed while we waited, so a person must look again"
                else:
                    item["ended"] = f"done: {self.desk.execute(number, item['action'], do)}"
            elif not item["reminded"] and age > self.desk.hours / 2:
                item["reminded"] = True
                out.append(f"{number} REMINDER: {item['question']}")
            if item["ended"]:
                out.append(f"{number} {item['ended']}")
        self.save()
        return out


if __name__ == "__main__":  # a day passes in a second, because we move the clock
    clock, folder = [time.time()], Path("data/wait-demo")
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.iterdir():
        old.unlink()
    waiting = Waiting(Desk(str(folder / "desk.db"), hours=24, now=lambda: clock[0]), folder / "waiting.json")
    facts = {name: {"estimate": 4200, "cover": "yes"} for name in ("C-1", "C-2", "C-3")}
    numbers = {name: waiting.pause(f"Pay 4200 dollars for {name}?", "claims-agent", {"claim": name, "pay": 4200}, facts[name], "nothing is paid")
               for name in facts}
    print("Paused:", numbers)
    for hour, event in [(1, ""), (13, ""), (14, "Lee approves C-1. C-2 is approved too, but its estimate has changed."), (25, ""), (26, "Lee tries to approve C-3 now.")]:
        clock[0] = waiting.items[numbers["C-1"]]["asked"] + hour * 3600
        if "C-1" in event:
            facts["C-2"]["estimate"] = 9000
            for name in ("C-1", "C-2"):
                waiting.desk.decide(numbers[name], "lee", True, "The report supports it.")
        if "C-3" in event:
            try:
                waiting.desk.decide(numbers["C-3"], "lee", True, "Sorry, I was away.")
            except PermissionError as exc:
                event += f" Refused: {exc}."
        print(f"\nHour {hour}. {event}")
        for line in waiting.check(lambda action: facts[action["claim"]], lambda action: f"paid {action['pay']}"):
            print("  ", line)
