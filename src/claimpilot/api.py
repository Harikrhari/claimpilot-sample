"""HTTP API (FastAPI). Run: uvicorn claimpilot.api:app --app-dir src"""
from __future__ import annotations

from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .models import Claim
from .pipeline import ClaimPilot
from .providers import ProviderError

app = FastAPI(title="ClaimPilot", version="0.1.0")
_pilot: ClaimPilot | None = None


def pilot() -> ClaimPilot:
    global _pilot
    if _pilot is None:
        _pilot = ClaimPilot()
    return _pilot


class ClaimIn(BaseModel):
    claim_id: str
    policy_id: str
    product: str = Field(pattern="^(auto|home|travel)$")
    loss_date: date
    reported_date: date
    amount: float = Field(gt=0)
    channel: str = "web"
    description: str = Field(max_length=4000)


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok", "env": pilot().settings.env}


@app.post("/claims/assess")
def assess(body: ClaimIn) -> dict:
    claim = Claim(**body.model_dump())
    try:
        return pilot().assess(claim).to_dict()
    except ProviderError as e:
        raise HTTPException(status_code=503, detail="No model provider available") from e
