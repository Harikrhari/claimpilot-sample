"""Deterministic risk signals. These run before any model call and are never delegated to a model."""
from __future__ import annotations

from .models import Claim, Policy, Signal

WEIGHTS = {"low": 0.1, "medium": 0.25, "high": 0.45}


def signals_for(claim: Claim, policy: Policy | None, history: list[Claim], g: dict) -> list[Signal]:
    out: list[Signal] = []
    if policy is None:
        return [Signal("NO_POLICY", "high", f"Policy {claim.policy_id} was not found.")]
    if not (policy.start_date <= claim.loss_date <= policy.end_date):
        out.append(Signal("OUTSIDE_TERM", "high", "Loss date is outside the policy term."))
    lag = (claim.reported_date - claim.loss_date).days
    if lag > g.get("late_report_days", 30):
        out.append(Signal("LATE_REPORT", "medium", f"Reported {lag} days after the loss."))
    age = (claim.loss_date - policy.start_date).days
    if 0 <= age < g.get("new_policy_days", 14):
        out.append(Signal("NEW_POLICY", "medium", f"Loss happened {age} days after the policy started."))
    if claim.amount > policy.coverage_limit:
        out.append(Signal("OVER_LIMIT", "high",
                          f"Claimed {claim.amount:,.2f} is over the {policy.coverage_limit:,.2f} limit."))
    for h in history:
        if (h.claim_id != claim.claim_id and h.policy_id == claim.policy_id
                and abs((h.loss_date - claim.loss_date).days) <= 30
                and abs(h.amount - claim.amount) / max(claim.amount, 1) < 0.05):
            out.append(Signal("POSSIBLE_DUPLICATE", "high", f"Similar claim {h.claim_id} on the same policy."))
            break
    return out


def risk_score(signals: list[Signal]) -> float:
    return round(min(1.0, sum(WEIGHTS[s.severity] for s in signals)), 2)
