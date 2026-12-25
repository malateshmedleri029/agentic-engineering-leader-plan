import os
import sys
import uuid
from datetime import UTC, datetime
from typing import Any

import boto3  # type: ignore[import-untyped]


class Memory:
    def __init__(self, person: str, client: Any = None) -> None:
        self.client = client or boto3.client("bedrock-agentcore")
        self.id = os.environ["MEMORY_ID"]
        self.person = person

    def tell(self, text: str) -> None:
        """Save something that a person said. AgentCore turns it into facts in the background."""
        self.client.create_event(
            memoryId=self.id, actorId=self.person, sessionId=f"session-{uuid.uuid4()}", eventTimestamp=datetime.now(UTC),
            payload=[{"conversational": {"role": "USER", "content": {"text": text}}}])

    def recall(self, question: str, top: int = 3) -> list[tuple[float, str]]:
        found = self.client.retrieve_memory_records(
            memoryId=self.id, namespace=f"/users/{self.person}/facts", searchCriteria={"searchQuery": question, "topK": top})
        return [(round(r.get("score", 0), 2), r["content"]["text"]) for r in found["memoryRecordSummaries"]]

    def plant(self, text: str) -> None:
        """Write a fact directly, without a conversation. We use it to test wrong memories."""
        self.client.batch_create_memory_records(memoryId=self.id, records=[{
            "requestIdentifier": uuid.uuid4().hex, "namespaces": [f"/users/{self.person}/facts"],
            "content": {"text": text}, "timestamp": datetime.now(UTC)}])


if __name__ == "__main__":
    action, name, words = sys.argv[1], sys.argv[2], " ".join(sys.argv[3:])
    memory = Memory(name)
    print(getattr(memory, action)(words) or "saved")
