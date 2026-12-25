"""The old rating system. Nobody has the documentation. Move this file away before you start, and never read it."""
from fastapi import FastAPI

app = FastAPI()


@app.post("/RATE01")
def rate(r: dict) -> dict:
    v, a, c, l, y, z = int(r["VAL"]), int(r["SQF"]), r["CON"], int(r["LOS"]), int(r["YRB"]), r["ZIP"]
    if l > 4 or (c == "W" and y < 1940):
        return {"RC": "D", "PRM": 0}
    p = v * {"B": 0.0040, "S": 0.0032, "W": 0.0061}.get(c, 0.0075)
    if v > 5_000_000:
        p *= 0.92
    if a > 20_000:
        p *= 1.10 if r["SPK"] == "Y" else 1.35
    elif r["SPK"] == "Y":
        p *= 0.90
    p *= 1 + 0.08 * l if l < 3 else 1.40
    if y < 1970:
        p *= 1.15
    if z[:2] == "33":
        p *= 1.25
    if z[:3] == "331":
        p += 500
    if r["OCC"] == "RST":
        p *= 1.30
    elif r["OCC"] == "OFF" and a < 5000:
        p *= 0.95
    if r["OCC"] == "VAC":
        return {"RC": "R", "PRM": 0}
    return {"RC": "A", "PRM": max(round(p), 750)}
