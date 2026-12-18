"""Generate SYNTHETIC claims and policies for ClaimPilot.

Every record here is made up. Names, emails, phone numbers and policy numbers
are fake and follow the same shape as production data so the pipeline, tests
and dashboards run end to end without touching real customer data.

Usage:
    python scripts/generate_dummy_data.py --claims 40 --seed 7
"""
from __future__ import annotations

import argparse
import json
import random
from datetime import date, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "dummy"

FIRST = ["Alex", "Sam", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Jamie", "Avery", "Quinn"]
LAST = ["Sample", "Testcase", "Example", "Demo", "Mockley", "Fixture", "Placeholder", "Dummy"]

PRODUCTS = {
    "auto": {"limit": (15000, 60000), "deductible": (250, 1000), "losses": [
        "Rear-ended at a traffic light, bumper and tail light damaged.",
        "Windshield cracked by road debris on the highway.",
        "Vehicle stolen from driveway overnight, police report filed.",
        "Hit a deer at night, front grille and radiator damaged.",
        "Car was used for ride share deliveries when another car hit it.",
    ]},
    "home": {"limit": (100000, 400000), "deductible": (500, 2500), "losses": [
        "Burst pipe in the kitchen flooded the floor and lower cabinets.",
        "Storm wind tore shingles off the roof, water came into the attic.",
        "Laptop and jewelry stolen during a break-in, back door forced.",
        "Basement flooded after heavy rain, the river overflowed nearby.",
        "Mold found behind the bathroom wall from a slow leak over years.",
    ]},
    "travel": {"limit": (5000, 20000), "deductible": (0, 250), "losses": [
        "Flight cancelled, paid for an extra hotel night and meals.",
        "Checked bag lost by the airline, bought replacement clothes.",
        "Hospital visit abroad for a broken wrist after a fall.",
        "Trip cancelled because of a pre-existing heart condition flare up.",
        "Phone stolen at a cafe abroad, no police report was made.",
    ]},
}
CHANNELS = ["web", "mobile", "phone", "agent"]


def fake_person(rnd: random.Random, i: int) -> dict:
    first, last = rnd.choice(FIRST), rnd.choice(LAST)
    return {
        "name": f"{first} {last}",
        # example.com and 555-01xx numbers are reserved for documentation.
        "email": f"{first.lower()}.{last.lower()}{i}@example.com",
        "phone": f"+1-202-555-01{rnd.randint(0, 99):02d}",
    }


def build(n_claims: int, seed: int) -> tuple[list[dict], list[dict]]:
    rnd = random.Random(seed)
    today = date(2026, 12, 1)
    policies, claims = [], []
    for p in range(max(12, n_claims // 3)):
        product = rnd.choice(list(PRODUCTS))
        spec = PRODUCTS[product]
        start = today - timedelta(days=rnd.randint(5, 900))
        policies.append({
            "policy_id": f"POL-{product[:2].upper()}-{p:05d}",
            "product": product,
            "start_date": start.isoformat(),
            "end_date": (start + timedelta(days=365 * 2)).isoformat(),
            "coverage_limit": float(rnd.randrange(*spec["limit"], 500)),
            "deductible": float(rnd.randrange(spec["deductible"][0], spec["deductible"][1] + 1, 50)),
            "holder": fake_person(rnd, p),
            "synthetic": True,
        })
    for i in range(n_claims):
        pol = rnd.choice(policies)
        spec = PRODUCTS[pol["product"]]
        loss = today - timedelta(days=rnd.randint(1, 120))
        report_lag = rnd.choice([0, 1, 2, 3, 5, 9, 45])
        amount = round(rnd.uniform(0.02, 0.6) * pol["coverage_limit"], 2)
        if rnd.random() < 0.1:
            amount = round(pol["coverage_limit"] * rnd.uniform(1.05, 1.4), 2)  # over limit on purpose
        desc = rnd.choice(spec["losses"])
        contact = pol["holder"]
        if rnd.random() < 0.4:  # people often paste contact details into free text
            desc += f" Call me on {contact['phone']} or email {contact['email']}."
        claims.append({
            "claim_id": f"CLM-{i:05d}",
            "policy_id": pol["policy_id"],
            "product": pol["product"],
            "loss_date": loss.isoformat(),
            "reported_date": min(today, loss + timedelta(days=report_lag)).isoformat(),
            "amount": amount,
            "channel": rnd.choice(CHANNELS),
            "description": desc,
            "claimant": contact,
            "synthetic": True,
        })
    # One deliberate duplicate so the duplicate check has something to find.
    dup = dict(claims[3], claim_id=f"CLM-{n_claims:05d}", channel="phone")
    claims.append(dup)
    return policies, claims


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--claims", type=int, default=40)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    policies, claims = build(args.claims, args.seed)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "policies.json").write_text(json.dumps(policies, indent=2) + "\n")
    with (OUT / "claims.jsonl").open("w") as f:
        for c in claims:
            f.write(json.dumps(c) + "\n")
    print(f"Wrote {len(policies)} policies and {len(claims)} claims to {OUT}")


if __name__ == "__main__":
    main()
