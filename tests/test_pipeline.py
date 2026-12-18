"""Runs fully offline against the synthetic data and the mock provider."""
import json
import os
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("APP_ENV", "dev")

from claimpilot.config import load_settings
from claimpilot.guardrails import parse_and_check
from claimpilot.models import Claim
from claimpilot.pipeline import ClaimPilot
from claimpilot.providers import ProviderError
from claimpilot.redact import redact
from claimpilot.router import Router

G = {"human_review_over_amount": 10000, "never_auto_decline": True}


@pytest.fixture(scope="module")
def pilot(tmp_path_factory):
    settings = load_settings("dev")
    settings.raw["audit"]["path"] = str(tmp_path_factory.mktemp("audit") / "audit.jsonl")
    return ClaimPilot(settings)


def test_redaction_removes_contact_details():
    text, counts = redact("Call +1-202-555-0142 or mail a.b@example.com, card 4111 1111 1111 1111")
    assert "555" not in text and "example.com" not in text and "4111" not in text
    assert counts == {"EMAIL": 1, "CARD": 1, "PHONE": 1}


def test_batch_runs_and_every_result_is_grounded(pilot):
    claims = {c.claim_id: c for c in pilot.source.claims()}
    results = pilot.run_batch()
    assert len(results) == 41
    for r in results:
        assert r.recommendation in {"approve", "refer", "decline_review"}
        if r.recommendation != "refer":
            assert r.cited_clauses, r.claim_id
        product = claims[r.claim_id].product
        assert all(c.lower().startswith(product) for c in r.cited_clauses), r.claim_id


def test_declines_always_need_a_person(pilot):
    for r in pilot.run_batch():
        if r.recommendation == "decline_review":
            assert r.human_review


def test_duplicate_is_caught(pilot):
    claims = pilot.source.claims()
    dup = claims[-1]
    r = pilot.assess(dup, history=claims)
    assert any(s.code == "POSSIBLE_DUPLICATE" for s in r.signals)
    assert r.human_review


def test_flood_is_flagged_as_exclusion(pilot):
    claim = Claim("CLM-T1", "POL-HO-00000", "home", date(2026, 11, 1), date(2026, 11, 2), 8000.0, "web",
                  "The river overflowed and flooded the ground floor.")
    r = pilot.assess(claim)
    assert r.recommendation == "decline_review" and "HOME-3.1" in r.cited_clauses and r.human_review


def test_large_claim_goes_to_human(pilot):
    claim = Claim("CLM-T2", "POL-HO-00000", "home", date(2026, 11, 1), date(2026, 11, 2), 50000.0, "web",
                  "Burst pipe flooded the kitchen floor.")
    assert pilot.assess(claim).human_review


def test_guardrail_strips_invented_citations():
    raw = json.dumps({"recommendation": "approve", "cited_clauses": ["MADE-UP-9.9"], "rationale": "x"})
    out, notes, human = parse_and_check(raw, {"HOME-1.1"}, 500, 0.0, G)
    assert out["recommendation"] == "refer" and out["cited_clauses"] == [] and human
    assert "ungrounded_citation_removed" in notes


def test_guardrail_handles_bad_json():
    out, notes, human = parse_and_check("not json", set(), 100, 0.0, G)
    assert out["recommendation"] == "refer" and human and notes == ["invalid_json"]


def test_router_falls_back_when_primary_is_down():
    class Down:
        name = "down"
        def complete(self, *a):
            raise ProviderError("outage")

    class Up:
        name = "up"
        def complete(self, *a):
            return "{}"

    r = Router({"triage": ["down", "up"]})
    r._cache = {"down": Down(), "up": Up()}
    assert r.complete("triage", "s", "u", {}) == ("{}", "up")


def test_audit_trail_has_no_raw_pii(pilot):
    pilot.run_batch(limit=10)
    text = Path(pilot.audit.path).read_text()
    assert "@example.com" not in text and "555-01" not in text
