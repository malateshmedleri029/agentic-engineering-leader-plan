from typing import Any

R: dict[str, float] = {"B": 0.0040, "S": 0.0032, "W": 0.0061}


def rate(r: dict[str, Any]) -> dict[str, Any]:
    if r["LOS"] > 4 or (r["CON"] == "W" and r["YRB"] < 1940):
        return {"RC": "D", "PRM": 0}
    if r["OCC"] == "VAC":
        return {"RC": "R", "PRM": 0}
    p = r["VAL"] * R.get(r["CON"], 0.0075)
    p *= 0.92 if r["VAL"] > 5e6 else 1
    p *= (1.1 if r["SPK"] == "Y" else 1.35) if r["SQF"] > 20000 else 0.9 if r["SPK"] == "Y" else 1
    p *= 1 + .08 * r["LOS"] if r["LOS"] < 3 else 1.4
    p *= 1.15 if r["YRB"] < 1970 else 1
    p *= 1.25 if r["ZIP"][:2] == "33" else 1
    p += 500 if r["ZIP"][:3] == "331" else 0
    p *= 1.3 if r["OCC"] == "RST" else .95 if r["OCC"] == "OFF" and r["SQF"] < 5000 else 1
    return {"RC": "A", "PRM": max(round(p), 750)}
