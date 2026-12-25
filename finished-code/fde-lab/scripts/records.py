import json
import os
import subprocess
import sys
from typing import Any

import httpx

ALLOWED = ["Id", "Name", "Industry", "Phone"]  # the agent never sees other fields, even if Salesforce would show them


def salesforce(path: str) -> Any:
    """The Salesforce command line keeps the sign-in, so no password is in our code."""
    org = json.loads(subprocess.run(["sf", "org", "display", "--json"], capture_output=True, text=True, check=True).stdout)["result"]
    reply = httpx.get(f"{org['instanceUrl']}/services/data/v{org['apiVersion']}{path}", headers={"Authorization": f"Bearer {org['accessToken']}"})
    reply.raise_for_status()
    return reply.json()


def account(name: str) -> dict[str, Any]:
    safe = name.replace("\\", "").replace("'", "")
    found = salesforce(f"/query?q=SELECT+{','.join(ALLOWED)}+FROM+Account+WHERE+Name+LIKE+'{safe}%25'+LIMIT+1")["records"]
    return {k: found[0][k] for k in ALLOWED} if found else {}


def ticket(title: str, about: str, key: str) -> dict[str, Any]:
    """Open a ticket in ServiceNow, once. The key makes a second try harmless."""
    base = f"https://{os.environ['SNOW_INSTANCE']}.service-now.com/api/now/table/incident"
    with httpx.Client(auth=(os.environ["SNOW_USER"], os.environ["SNOW_PASSWORD"]), headers={"Accept": "application/json"}, timeout=30) as http:
        old = http.get(base, params={"sysparm_query": f"correlation_id={key}", "sysparm_fields": "number,state", "sysparm_limit": 1})
        old.raise_for_status()
        if old.json()["result"]:
            return {**old.json()["result"][0], "new": False}
        made = http.post(base, json={"short_description": title, "description": about, "correlation_id": key})
        made.raise_for_status()
        return {"number": made.json()["result"]["number"], "new": True}


if __name__ == "__main__":
    if sys.argv[1] == "account":
        print(account(sys.argv[2]))
    else:
        print(ticket(sys.argv[2], "Opened by the lab.", key=sys.argv[3]))
