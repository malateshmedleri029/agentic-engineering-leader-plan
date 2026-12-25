import sys

import boto3
from botocore.exceptions import ClientError

role, table = sys.argv[1], sys.argv[2]
sts = boto3.client("sts")
account = sts.get_caller_identity()["Account"]
login = sts.assume_role(RoleArn=f"arn:aws:iam::{account}:role/agent-{role}", RoleSessionName="ana-claim-C-1", DurationSeconds=900)
keys = login["Credentials"]
db = boto3.client("dynamodb", aws_access_key_id=keys["AccessKeyId"], aws_secret_access_key=keys["SecretAccessKey"],
                  aws_session_token=keys["SessionToken"])
try:
    db.put_item(TableName=table, Item={"id": {"S": "C-1"}})
    print(role, "wrote to", table)
except ClientError as exc:
    print(role, "was refused on", table, "-", exc.response["Error"]["Code"])
print("These keys stop working at", keys["Expiration"])
