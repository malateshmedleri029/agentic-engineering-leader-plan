from typing import Any

from fde_lab.llm import ask, user

FACTS = ["My name is Ana Ruiz.", "My policy is P-100.", "The loss was on March 15.",
         "The basement flooded.", "The water heater is ruined.", "Repairs may cost 4200 dollars."]


def size(messages: list[dict[str, Any]]) -> int:
    return sum(len(b.get("text", "")) for m in messages for b in m["content"])


def compact(messages: list[dict[str, Any]], client: Any = None) -> list[dict[str, Any]]:
    """Replace all but the last two messages with a summary."""
    old, recent = messages[:-2], messages[-2:]
    story = "\n".join(f"{m['role']}: {b['text']}" for m in old for b in m["content"] if "text" in b)
    summary = ask([user("List every fact about the claim in short bullets. Keep names, IDs, dates and "
                        "amounts exactly:\n" + story)], client=client).text
    return [user("Notes so far:\n" + summary),
            {"role": "assistant", "content": [{"text": "Understood."}]}, *recent]


def chat(turns: int, limit: int | None, client: Any = None) -> tuple[int, list[dict[str, Any]]]:
    messages: list[dict[str, Any]] = []
    total = 0
    for turn in range(turns):
        fact = FACTS[turn] if turn < len(FACTS) else f"Give me general storm safety tip number {turn}."
        messages.append(user(fact))
        reply = ask(messages, client=client)
        messages.append(reply.message)
        total += reply.tokens_in
        if limit and size(messages) > limit:
            messages = compact(messages, client)
    return total, messages


if __name__ == "__main__":
    for limit in (None, 6000):
        total, history = chat(30, limit)
        history.append(user("What are my name, policy, loss date and repair cost?"))
        print(f"limit {limit}: {total} input tokens")
        print("  " + ask(history).text.replace("\n", " "))
