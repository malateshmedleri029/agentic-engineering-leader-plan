import sys

import boto3

memory_id, person = sys.argv[1], sys.argv[2]
client = boto3.client("bedrock-agentcore")
removed = 0
for namespace in (f"/users/{person}/facts", f"/episodes/{person}"):
    pages = client.get_paginator("list_memory_records").paginate(memoryId=memory_id, namespace=namespace)
    for record in [r for page in pages for r in page["memoryRecordSummaries"]]:
        client.delete_memory_record(memoryId=memory_id, memoryRecordId=record["memoryRecordId"])
        removed += 1
sessions = client.get_paginator("list_sessions").paginate(memoryId=memory_id, actorId=person)
for session in [s for page in sessions for s in page["sessionSummaries"]]:
    ids = {"memoryId": memory_id, "actorId": person, "sessionId": session["sessionId"]}
    events = client.get_paginator("list_events").paginate(**ids, includePayloads=False)
    for event in [e for page in events for e in page["events"]]:
        client.delete_event(**ids, eventId=event["eventId"])
        removed += 1
print(f"removed {removed} items for {person}")
