from typing import Any

from fde_lab.agent import run


class Fake:
    """Replays scripted model replies."""

    def __init__(self, *replies: list[dict[str, Any]]) -> None:
        self.replies = list(replies)

    def converse(self, **_: Any) -> dict[str, Any]:
        content = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        return {"output": {"message": {"role": "assistant", "content": content}},
                "stopReason": "end_turn", "usage": {"inputTokens": 10, "outputTokens": 5}}


def call(policy_id: str) -> list[dict[str, Any]]:
    return [{"toolUse": {"toolUseId": "t1", "name": "lookup_policy", "input": {"policy_id": policy_id}}}]


def test_recovers_from_a_tool_error() -> None:
    outcome = run("?", client=Fake(call("100"), call("P-100"), [{"text": "done"}]))
    assert outcome["answer"] == "done"
    assert outcome["steps"] == 3
    assert outcome["messages"][2]["content"][0]["toolResult"]["status"] == "error"


def test_stops_at_the_limit() -> None:
    outcome = run("?", max_steps=4, client=Fake(call("P-100")))
    assert outcome["answer"].startswith("Stopped")
