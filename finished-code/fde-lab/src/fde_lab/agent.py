import json
import sys
from collections.abc import Callable
from typing import Any

from fde_lab.llm import ask, user
from fde_lab.tools import REGISTRY, TOOLS

SYSTEM = ("You help with insurance policies. Use tools for facts. "
          "If a tool fails, read the error and correct yourself. If you can't find a fact, say so.")


def run_tool(call: dict[str, Any], registry: dict[str, Callable[..., Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {"toolUseId": call["toolUseId"]}
    try:
        result["content"] = [{"json": registry[call["name"]](**call["input"])}]
    except Exception as exc:  # noqa: BLE001 - the model needs to see every failure
        result["content"] = [{"text": f"{type(exc).__name__}: {exc}"}]
        result["status"] = "error"
    return {"toolResult": result}


def run(question: str, max_steps: int = 8, system: str = SYSTEM, tools: dict[str, Any] = TOOLS,
        registry: dict[str, Callable[..., Any]] = REGISTRY, client: Any = None,
        log: Callable[[str], None] = print) -> dict[str, Any]:
    messages = [user(question)]
    tokens = 0
    for step in range(1, max_steps + 1):
        reply = ask(messages, system=system, tools=tools, client=client)
        tokens += reply.tokens_in + reply.tokens_out
        messages.append(reply.message)
        if not reply.calls:
            return {"answer": reply.text, "steps": step, "tokens": tokens, "messages": messages}
        results = [run_tool(call, registry) for call in reply.calls]
        for call, result in zip(reply.calls, results):
            log(f"step {step}: {call['name']} {json.dumps(call['input'])} -> "
                f"{result['toolResult'].get('status', 'ok')}")
        messages.append({"role": "user", "content": results})
    return {"answer": "Stopped: step limit reached.", "steps": max_steps, "tokens": tokens, "messages": messages}


if __name__ == "__main__":
    outcome = run(" ".join(sys.argv[1:]))
    print(outcome["answer"])
    print(f"{outcome['steps']} steps, {outcome['tokens']} tokens")
