import hashlib
import hmac
import os
import re

PATTERNS = {
    "email": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    "phone": r"(?:\+?1[ .-]?)?(?:\(\d{3}\) ?|\b\d{3}[ .-])\d{3}[ .-]\d{4}\b",
    "card": r"\b(?:\d[ -]?){13,16}\b",
    "street": r"\b\d+ (?:[A-Z]\w+ )+(?:St|Street|Rd|Road|Ave|Avenue|Ln|Lane|Dr|Drive)\b",
}


def reference(kind: str, value: str) -> str:
    key = os.environ.get("PRIVACY_KEY", "lab-only-key").encode()
    return f"[{kind}-{hmac.new(key, value.strip().lower().encode(), hashlib.sha256).hexdigest()[:6]}]"


def redact(text: str, names: list[str] | None = None) -> str:
    for name in sorted(names or [], key=len, reverse=True):
        if name:
            text = re.sub(re.escape(name), lambda m: reference("name", m.group()), text, flags=re.IGNORECASE)
    for kind, pattern in PATTERNS.items():
        text = re.sub(pattern, lambda m, kind=kind: reference(kind, m.group()), text)  # type: ignore[misc]
    return text
