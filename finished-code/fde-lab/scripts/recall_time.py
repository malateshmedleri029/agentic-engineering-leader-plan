"""How long does your agent need to remember? Compares three useful facts with everything it knows about a person."""
import sys
import time
from typing import Any

import boto3


def main(memory_id: str, person: str, question: str, times: int = 10) -> None:
    client: Any = boto3.client("bedrock-agentcore")
    place = {"memoryId": memory_id, "namespace": f"/users/{person}/facts"}

    def three() -> list[Any]:
        return client.retrieve_memory_records(**place, searchCriteria={"searchQuery": question, "topK": 3})["memoryRecordSummaries"]

    def everything() -> list[Any]:
        pages = client.get_paginator("list_memory_records").paginate(**place)
        return [r for page in pages for r in page["memoryRecordSummaries"]]

    print(f"{'recall':18}{'middle':>8}{'slowest':>9}{'facts':>7}{'words':>7}")
    for name, recall in (("three that fit", three), ("everything", everything)):
        took, found = [], []
        for _ in range(times):
            start = time.perf_counter()
            found = recall()
            took.append((time.perf_counter() - start) * 1000)
        took.sort()
        size = sum(len(r["content"]["text"].split()) for r in found)
        print(f"{name:18}{took[len(took) // 2]:>5.0f} ms{took[-1]:>6.0f} ms{len(found):>7}{size:>7}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], " ".join(sys.argv[3:]) or "How does this person like to be contacted?")
