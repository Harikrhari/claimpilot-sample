"""Offline stand-in for an LLM so dev and CI are free, fast and deterministic.

It reads the same structured context the real prompt is built from and applies simple
keyword rules. It is NOT a claims model; it only lets the pipeline run end to end.
"""
from __future__ import annotations

import json

EXCLUSION_TRIGGERS = {
    "AUTO-3.1": ["wear", "rust", "breakdown"],
    "AUTO-3.2": ["ride share", "delivery", "for hire"],
    "HOME-3.1": ["flood", "river", "overflowed"],
    "HOME-3.2": ["mold", "slow leak", "gradual"],
    "TRAVEL-3.1": ["pre-existing"],
    "TRAVEL-3.2": ["no police report"],
}


class MockProvider:
    name = "mock"

    def complete(self, system: str, user: str, context: dict) -> str:
        text = context["claim_text"].lower()
        clauses = {c["clause_id"]: c for c in context["clauses"]}
        for cid, words in EXCLUSION_TRIGGERS.items():
            if cid in clauses and any(w in text for w in words):
                return json.dumps({
                    "recommendation": "decline_review",
                    "coverage_assessment": "likely_excluded",
                    "cited_clauses": [cid],
                    "rationale": f"The description matches exclusion {cid} ({clauses[cid]['title']}).",
                })
        cover = [c for c in clauses if "-1." in c]
        high = [s for s in context["signals"] if s["severity"] == "high"]
        if high:
            return json.dumps({
                "recommendation": "refer",
                "coverage_assessment": "needs_investigation",
                "cited_clauses": cover[:1],
                "rationale": "Risk signals need an adjuster: " + "; ".join(s["detail"] for s in high),
            })
        return json.dumps({
            "recommendation": "approve",
            "coverage_assessment": "covered",
            "cited_clauses": cover[:1],
            "rationale": f"The loss fits {cover[0] if cover else 'the cover section'} and no high risk signals were found.",
        })
