import re

from fde_lab.guard_input import Verdict
from fde_lab.privacy import PATTERNS

OUR_SITES = ("example.com",)
PROMISES = r"\b(we (will )?(pay|approve)|(is|are) (covered|approved)|you will (get|receive) (the )?(money|payment)|guarantee)\b"


def check_output(text: str, facts: str) -> Verdict:
    reasons = [f"contains a {kind}" for kind in ("ssn", "card", "phone") if re.search(PATTERNS[kind], text) and
               re.search(PATTERNS[kind], text).group() not in facts]  # type: ignore[union-attr]
    if promise := re.search(PROMISES, text, re.IGNORECASE):
        reasons.append(f"makes a promise: {promise.group()!r}")
    for host in re.findall(r"https?://([^/\s:]+)", text):
        if not any(host == site or host.endswith("." + site) for site in OUR_SITES):
            reasons.append(f"links to {host}")
    known = set(re.findall(r"\d+", facts.replace(",", "")))
    amounts = re.findall(r"\$\s?([\d,]+)|([\d,]+) dollars", text)
    reasons += [f"{a or b} is not in the facts" for a, b in amounts if (a or b).replace(",", "") not in known]
    return Verdict(action="block" if reasons else "allow", reasons=reasons, text=text)
