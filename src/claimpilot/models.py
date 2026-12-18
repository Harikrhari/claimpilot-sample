"""Data contracts shared by every stage. Production sources must map to these shapes."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date


@dataclass
class Claim:
    claim_id: str
    policy_id: str
    product: str
    loss_date: date
    reported_date: date
    amount: float
    channel: str
    description: str
    claimant: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d: dict) -> Claim:
        return cls(
            claim_id=d["claim_id"], policy_id=d["policy_id"], product=d["product"],
            loss_date=date.fromisoformat(str(d["loss_date"])),
            reported_date=date.fromisoformat(str(d["reported_date"])),
            amount=float(d["amount"]), channel=d.get("channel", "unknown"),
            description=d.get("description", ""), claimant=d.get("claimant", {}),
        )


@dataclass
class Policy:
    policy_id: str
    product: str
    start_date: date
    end_date: date
    coverage_limit: float
    deductible: float

    @classmethod
    def from_dict(cls, d: dict) -> Policy:
        return cls(
            policy_id=d["policy_id"], product=d["product"],
            start_date=date.fromisoformat(d["start_date"]), end_date=date.fromisoformat(d["end_date"]),
            coverage_limit=float(d["coverage_limit"]), deductible=float(d["deductible"]),
        )


@dataclass
class Clause:
    clause_id: str
    title: str
    text: str
    score: float = 0.0


@dataclass
class Signal:
    code: str
    severity: str  # low | medium | high
    detail: str


@dataclass
class Assessment:
    claim_id: str
    recommendation: str  # approve | refer | decline_review
    coverage_assessment: str
    cited_clauses: list[str]
    rationale: str
    risk_score: float
    signals: list[Signal]
    task: str
    model: str
    human_review: bool
    guardrail_notes: list[str] = field(default_factory=list)
    payable_estimate: float | None = None

    def to_dict(self) -> dict:
        return asdict(self)
