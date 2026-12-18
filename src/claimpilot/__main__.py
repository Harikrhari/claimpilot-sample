"""Batch run over the configured source: python -m claimpilot --limit 10"""
from __future__ import annotations

import argparse
import json
from collections import Counter

from .pipeline import ClaimPilot


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--json", action="store_true", help="print full assessments as JSON lines")
    args = ap.parse_args()
    results = ClaimPilot().run_batch(args.limit)
    for r in results:
        if args.json:
            print(json.dumps(r.to_dict(), default=str))
        else:
            flag = "HUMAN" if r.human_review else "auto "
            print(f"{r.claim_id}  {r.recommendation:<15} {flag}  risk={r.risk_score:<4} "
                  f"model={r.model:<8} cites={','.join(r.cited_clauses) or '-'}")
    c = Counter(r.recommendation for r in results)
    print(f"\n{len(results)} claims: " + ", ".join(f"{k}={v}" for k, v in sorted(c.items()))
          + f", human review={sum(r.human_review for r in results)}")


if __name__ == "__main__":
    main()
