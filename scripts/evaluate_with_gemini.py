"""Nightly evaluation on Google Cloud: Gemini gives an independent second opinion on each assessment,
and the results land in BigQuery for dashboards (agreement rate, human-review rate, drift by product).

    APP_ENV=dev python scripts/evaluate_with_gemini.py --limit 20 --dry-run     # offline, prints rows
    APP_ENV=test python scripts/evaluate_with_gemini.py                         # writes to BQ_TABLE
Env for real runs: GCP_PROJECT, GCP_REGION, VERTEX_MODEL_EVAL, BQ_TABLE
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from claimpilot.pipeline import ClaimPilot

JUDGE = """You review an AI claims recommendation. Given the cited policy clauses and the redacted
description, answer only JSON: {"agrees": true|false, "note": "<max 30 words>"}."""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--dry-run", action="store_true", help="skip Gemini and BigQuery")
    args = ap.parse_args()

    pilot = ClaimPilot()
    claims = {c.claim_id: c for c in pilot.source.claims()}
    judge = None
    if not args.dry_run:
        from claimpilot.providers import build
        judge = build("vertex_gemini_eval")

    rows = []
    for a in pilot.run_batch(args.limit):
        c = claims[a.claim_id]
        agrees, note = None, "dry run"
        if judge:
            verdict = json.loads(judge.complete(JUDGE, json.dumps({
                "recommendation": a.recommendation, "rationale": a.rationale,
                "cited_clauses": a.cited_clauses, "signals": [s.code for s in a.signals]}), {}))
            agrees, note = bool(verdict.get("agrees")), str(verdict.get("note", ""))[:300]
        rows.append({
            "assessed_at": datetime.now(UTC).isoformat(), "claim_id": a.claim_id,
            "product": c.product, "amount": c.amount, "recommendation": a.recommendation,
            "cited_clauses": a.cited_clauses, "risk_score": a.risk_score,
            "signals": [s.code for s in a.signals], "model": a.model, "human_review": a.human_review,
            "evaluator_agrees": agrees, "evaluator_note": note,
        })

    if args.dry_run:
        for r in rows[:5]:
            print(json.dumps(r))
        print(f"... {len(rows)} rows prepared (dry run, nothing written)")
        return
    from google.cloud import bigquery
    errors = bigquery.Client(project=os.environ["GCP_PROJECT"]).insert_rows_json(os.environ["BQ_TABLE"], rows)
    if errors:
        raise SystemExit(f"BigQuery insert errors: {errors[:3]}")
    print(f"Wrote {len(rows)} rows to {os.environ['BQ_TABLE']}")


if __name__ == "__main__":
    main()
