"""Output guardrails: schema, grounding, decision policy. Runs after every model call."""
from __future__ import annotations

import json

ALLOWED = {"approve", "refer", "decline_review"}


def parse_and_check(raw: str, retrieved_ids: set[str], amount: float, risk: float, g: dict) -> tuple[dict, list[str], bool]:
    notes: list[str] = []
    try:
        out = json.loads(raw)
    except json.JSONDecodeError:
        return ({"recommendation": "refer", "coverage_assessment": "unknown", "cited_clauses": [],
                 "rationale": "Model output was not valid JSON."}, ["invalid_json"], True)

    if out.get("recommendation") not in ALLOWED:
        notes.append("unknown_recommendation")
        out["recommendation"] = "refer"

    cited = [c for c in out.get("cited_clauses", []) if isinstance(c, str)]
    grounded = [c for c in cited if c in retrieved_ids]
    if len(grounded) != len(cited):
        notes.append("ungrounded_citation_removed")
    out["cited_clauses"] = grounded
    if out["recommendation"] != "refer" and not grounded:
        notes.append("no_grounded_citation")
        out["recommendation"] = "refer"

    human = False
    if out["recommendation"] == "decline_review" and g.get("never_auto_decline", True):
        human = True
        notes.append("declines_always_go_to_a_person")
    if amount > g.get("human_review_over_amount", 10000):
        human = True
        notes.append("amount_over_review_threshold")
    if risk >= 0.45:
        human = True
        notes.append("high_risk_score")
    if out["recommendation"] == "refer":
        human = True
    out["rationale"] = str(out.get("rationale", ""))[:800]
    return out, notes, human
