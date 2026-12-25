import json
import time

import boto3

logs = boto3.client("logs")
group, stream = "/claims-desk/lab", f"run-{int(time.time())}"
if not logs.describe_log_groups(logGroupNamePrefix=group)["logGroups"]:
    logs.create_log_group(logGroupName=group)
    logs.put_retention_policy(logGroupName=group, retentionInDays=7)
logs.create_log_stream(logGroupName=group, logStreamName=stream)
now = int(time.time() * 1000)
events = []
for i in range(40):
    failed = i % 8 == 3
    line = {"event": "extract_failed" if failed else "extract_ok", "trace": f"t{i:03}",
            "field": "amount" if failed else None, "ms": 300 + 20 * i}
    events.append({"timestamp": now + i, "message": json.dumps(line)})
logs.put_log_events(logGroupName=group, logStreamName=stream, logEvents=events)
print(f"sent {len(events)} events to {group}")
