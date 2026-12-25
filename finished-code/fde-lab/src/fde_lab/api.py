from fastapi import FastAPI, HTTPException

from fde_lab.models import Claim

app = FastAPI(title="Claims desk")
store: dict[str, Claim] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/claims", status_code=201)
def create(claim: Claim) -> dict[str, str]:
    if claim.claim_id in store and store[claim.claim_id] != claim:
        raise HTTPException(409, "claim ID already used with different data")
    store[claim.claim_id] = claim
    return {"claim_id": claim.claim_id, "status": "received"}


@app.get("/claims/{claim_id}")
def read(claim_id: str) -> Claim:
    if claim_id not in store:
        raise HTTPException(404, "claim not found")
    return store[claim_id]
