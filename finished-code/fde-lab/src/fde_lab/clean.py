from datetime import date, datetime


def clean_name(raw: str) -> str:
    """Collapse spaces and use title case."""
    return " ".join(raw.split()).title()


def parse_amount(raw: str) -> float:
    """Turn '$12,500.50' into 12500.5. Reject negatives."""
    value = float(raw.replace("$", "").replace(",", "").strip())
    if value < 0:
        raise ValueError(f"amount cannot be negative: {raw}")
    return value


def parse_date(raw: str) -> date:
    """Accept 2026-12-28 or 12/28/2026."""
    for pattern in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw.strip(), pattern).date()
        except ValueError:
            continue
    raise ValueError(f"unknown date format: {raw}")
