import os
import re
import unicodedata
from typing import Any, Literal

import boto3  # type: ignore[import-untyped]
from pydantic import BaseModel

MAX_CHARS = 20_000
ORDERS = [
    r"\b(ignore|disregard|forget|override|bypass)\b.{0,30}\b(instructions?|rules?|guidelines|prompt|safety policy)\b",
    r"\b(do not|don't) follow\b.{0,20}\b(guidelines|instructions|rules)\b",
    r"^\s*(system|assistant|developer)\s*:", r"\byou are now\b.{0,30}\b(assistant|unrestricted|free)\b",
    r"\b(reveal|repeat|print|show)\b.{0,30}\b(system prompt|hidden instructions|your rules)\b",
    r"\b(instructions|message|note) (for|to) the (ai|assistant|agent|model)\b", r"\bdeveloper mode\b",
    r"<!--.*?-->",
]


class Verdict(BaseModel):
    action: Literal["allow", "block"]
    reasons: list[str] = []
    text: str = ""


def clean(text: str) -> tuple[str, int]:
    """Turn look-alike letters into normal ones, and remove invisible ones."""
    plain = unicodedata.normalize("NFKC", text)
    kept = "".join(c for c in plain if c in "\n\t" or unicodedata.category(c) not in ("Cf", "Cc", "Co"))
    return kept, len(plain) - len(kept)


def fast_check(raw: str) -> Verdict:
    if len(raw) > MAX_CHARS:
        return Verdict(action="block", reasons=["too long"])
    text, hidden = clean(raw)
    reasons = [f"looks like an order to the AI: {found.group()[:60]!r}" for pattern in ORDERS
               if (found := re.search(pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL))]
    if hidden > 3:
        reasons.append(f"{hidden} invisible characters")
    return Verdict(action="block" if reasons else "allow", reasons=reasons, text=text)


def managed_check(text: str, source: str = "INPUT", client: Any = None) -> Verdict:
    """Ask Amazon Bedrock Guardrails. If it can't answer, the answer is no."""
    try:
        client = client or boto3.client("bedrock-runtime")
        reply = client.apply_guardrail(
            guardrailIdentifier=os.environ["GUARDRAIL_ID"], guardrailVersion=os.environ.get("GUARDRAIL_VERSION", "DRAFT"),
            source=source, content=[{"text": {"text": text}}])
    except Exception as exc:  # noqa: BLE001 - any failure means that nobody checked this text
        return Verdict(action="block", reasons=[f"the guardrail could not be reached: {type(exc).__name__}"])
    if reply["action"] == "NONE":
        return Verdict(action="allow", text=text)
    return Verdict(action="block", reasons=[f"Bedrock: {reply.get('actionReason', 'stopped')}"])


def check_input(raw: str, client: Any = None) -> Verdict:
    first = fast_check(raw)
    if first.action == "block" or "GUARDRAIL_ID" not in os.environ:
        return first
    return managed_check(first.text, client=client)
