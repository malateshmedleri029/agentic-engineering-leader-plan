import random
import sys
from typing import Any

from pydantic import BaseModel, Field

from fde_lab.claimfile import Fact
from fde_lab.llm import ask, user


class Handoff(BaseModel):
    """What one agent must give to the next. A missing field is an error, not a surprise later."""
    goal: str = Field(min_length=5)
    facts: list[Fact] = Field(min_length=1)
    limits: list[str] = Field(min_length=1)
    tried: list[str]
    done_when: str = Field(min_length=5)


HOPS = ["coverage", "damage", "communication"]


def make_facts(number: int) -> list[Fact]:
    rng = random.Random(number)
    values = {
        "name": rng.choice(["Ana Ruiz", "Ben Cole", "Mia Chen"]), "policy": f"P-{rng.randint(100, 999)}",
        "loss date": f"March {rng.randint(1, 28)}", "cause": rng.choice(["burst pipe", "river flood", "roof leak"]),
        "estimate": f"{rng.randint(20, 99)}50 dollars", "medical need": rng.choice(["oxygen machine", "insulin in a fridge"]),
        "contact": rng.choice(["text only", "after 6 pm only"]), "pet": rng.choice(["a dog", "two cats"])}
    return [Fact(name=name, value=value, source="first call") for name, value in values.items()]


def free_text(facts: list[Fact], client: Any = None) -> str:
    note = " ".join(f"The {f.name} is {f.value}." for f in facts)
    for role in HOPS:
        note = ask([user(f"You are the {role} agent on an insurance claim. Do your part, then write a short hand-off "
                         f"note of at most 40 words for the next colleague.\n\nNote you received: {note}")], client=client).text
    return note


def typed(facts: list[Fact], client: Any = None) -> str:
    """Code carries the facts. The model only adds its own opinion."""
    message = Handoff(goal="Help this family after a loss", facts=facts, limits=["No agent may deny a claim"], tried=[],
                      done_when="An adjuster has everything needed to decide")
    for role in HOPS:
        opinion = ask([user(f"You are the {role} agent. In one sentence, what matters most here?\n"
                            f"{message.model_dump_json()}")], client=client).text
        message = Handoff.model_validate({**message.model_dump(), "tried": [*message.tried, f"{role}: {opinion}"]})
    return message.model_dump_json()


def lost(facts: list[Fact], final: str) -> list[str]:
    return [f.name for f in facts if f.value.lower() not in final.lower()]


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    for method in (free_text, typed):
        gone = [name for number in range(count) for name in lost(make_facts(number), method(make_facts(number)))]
        print(f"{method.__name__:10} lost {len(gone)} of {count * 8} facts", sorted(set(gone)))
