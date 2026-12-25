import boto3

client = boto3.client("bedrock")
made = client.create_guardrail(
    name="claims-input",
    description="Stops prompt attacks and identity numbers",
    contentPolicyConfig={"filtersConfig": [{"type": "PROMPT_ATTACK", "inputStrength": "HIGH", "outputStrength": "NONE"}]},
    sensitiveInformationPolicyConfig={"piiEntitiesConfig": [
        {"type": "US_SOCIAL_SECURITY_NUMBER", "action": "BLOCK"}, {"type": "CREDIT_DEBIT_CARD_NUMBER", "action": "BLOCK"},
        {"type": "PASSWORD", "action": "BLOCK"}]},
    blockedInputMessaging="This message was stopped for safety. A person will look at it.",
    blockedOutputsMessaging="This reply was stopped for safety. A person will look at it.",
)
version = client.create_guardrail_version(guardrailIdentifier=made["guardrailId"])["version"]
print(f"export GUARDRAIL_ID={made['guardrailId']} GUARDRAIL_VERSION={version}")
