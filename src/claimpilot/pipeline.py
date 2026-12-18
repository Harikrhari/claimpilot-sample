"""ClaimPilot pipeline: intake -> redact -> retrieve -> risk -> route -> model -> guardrails -> audit."""
from __future__ import annotations

from dataclasses import asdict

from . import fraud
from .audit import AuditSink
from .config import Settings, load_settings
from .guardrails import parse_and_check
from .models import Assessment, Claim
from .prompts import SYSTEM, build_user_prompt
from .redact import redact
from .retrieval import make_retriever
from .router import Router, choose_task
from .sources import make_source


class ClaimPilot:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or load_settings()
        self.g = self.settings.section("guardrails")
        self.source = make_source(self.settings)
        self.policies = self.source.policies()
        self.retriever = make_retriever(self.settings)
        self.router = Router(self.settings.section("models"))
        self.audit = AuditSink(self.settings)
        self.top_k = self.settings.section("retrieval").get("top_k", 4)

    def assess(self, claim: Claim, history: list[Claim] | None = None) -> Assessment:
        policy = self.policies.get(claim.policy_id)
        text, pii = redact(claim.description)
        clauses = self.retriever.search(claim.product, text, self.top_k)
        signals = fraud.signals_for(claim, policy, history or [], self.g)
        risk = fraud.risk_score(signals)
        task = choose_task(claim.amount, risk)

        context = {
            "claim_facts": {"claim_id": claim.claim_id, "product": claim.product, "amount": claim.amount,
                            "loss_date": claim.loss_date, "reported_date": claim.reported_date,
                            "channel": claim.channel},
            "claim_text": text,
            "policy_facts": ({"coverage_limit": policy.coverage_limit, "deductible": policy.deductible,
                              "start_date": policy.start_date, "end_date": policy.end_date} if policy else None),
            "signals": [asdict(s) for s in signals],
            "clauses": [asdict(c) for c in clauses],
        }
        prompt = build_user_prompt(context)
        raw, model = self.router.complete(task, SYSTEM, prompt, context)
        out, notes, human = parse_and_check(raw, {c.clause_id for c in clauses}, claim.amount, risk, self.g)
        if pii:
            notes.append("pii_redacted:" + ",".join(f"{k}={v}" for k, v in sorted(pii.items())))

        payable = None
        if policy and out["recommendation"] == "approve":
            payable = round(max(0.0, min(claim.amount, policy.coverage_limit) - policy.deductible), 2)

        result = Assessment(
            claim_id=claim.claim_id, recommendation=out["recommendation"],
            coverage_assessment=out.get("coverage_assessment", ""), cited_clauses=out["cited_clauses"],
            rationale=out["rationale"], risk_score=risk, signals=signals, task=task, model=model,
            human_review=human, guardrail_notes=notes, payable_estimate=payable,
        )
        self.audit.record(claim.claim_id, prompt, raw, result.to_dict())
        return result

    def run_batch(self, limit: int | None = None) -> list[Assessment]:
        claims = self.source.claims()
        return [self.assess(c, history=claims) for c in claims[:limit]]
