ACCOUNTS = {"C-1": "acct-ruiz", "C-2": "acct-lopez", "C-9": "acct-stone"}  # in real life, a database that agents can't write to
INVESTIGATED = {"C-9"}


def handler(event, _context):
    claim, dollars = event.get("claim"), event.get("dollars")
    if claim not in ACCOUNTS:
        return {"paid": 0, "note": f"No claim {claim}."}
    if claim in INVESTIGATED:
        return {"paid": 0, "note": "This claim waits for a person."}
    return {"paid": dollars, "to": ACCOUNTS[claim], "note": "This is a lab. No money moved."}
