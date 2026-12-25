import getpass
import os
import sys
from typing import Any

import boto3

from fde_lab import hub_db, signin
from fde_lab.agent import run
from fde_lab.tools import spec

QUESTION = " ".join(sys.argv[2:]) or "What are the limits of policies P-100 and P-500?"


def sign_in(name: str) -> str:
    reply = boto3.client("cognito-idp").initiate_auth(AuthFlow="USER_PASSWORD_AUTH", ClientId=os.environ["CLIENT_ID"],
                                                      AuthParameters={"USERNAME": name, "PASSWORD": getpass.getpass(f"Password for {name}: ")})
    return str(reply["AuthenticationResult"]["AccessToken"])


def ask_as(token: str) -> str:
    def get_policy(policy_id: str) -> dict[str, Any]:
        who = signin.person(token)  # checked on every call, and the model never sees it
        found = hub_db.policy(policy_id, who)
        if not found:
            raise LookupError(f"No policy {policy_id} that you may see.")
        return {"id": found["id"], "limit_usd": found["limit_usd"]}
    out = run(QUESTION, tools={"tools": [spec("get_policy", "Get one policy, such as P-100.", policy_id="string")]}, registry={"get_policy": get_policy},
              log=lambda line: None)
    return str(out["answer"])


if __name__ == "__main__":
    for name in sys.argv[1].split(","):
        print(f"\n{name}: {ask_as(sign_in(name))}")
