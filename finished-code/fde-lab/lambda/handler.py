import json
import os
import urllib.parse

import boto3
from botocore.exceptions import ClientError

s3, db = boto3.client("s3"), boto3.client("dynamodb")


def handler(event, _context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        claim = json.loads(s3.get_object(Bucket=bucket, Key=key)["Body"].read())
        if "claim_id" not in claim:
            raise ValueError(f"{key} has no claim_id")
        try:
            db.put_item(
                TableName=os.environ["TABLE"],
                Item={"claim_id": {"S": claim["claim_id"]}, "body": {"S": json.dumps(claim)}},
                ConditionExpression="attribute_not_exists(claim_id)",
            )
            print(json.dumps({"event": "stored", "claim_id": claim["claim_id"]}))
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
            print(json.dumps({"event": "duplicate_ignored", "claim_id": claim["claim_id"]}))
