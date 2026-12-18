# ClaimPilot: GenAI claims decision support on Azure, AWS and Google Cloud

A sample solution package by Harikrishnan Rajaram, multicloud and AI solution architect.
It shows the deliverables of a typical engagement: the architecture, working code with
synthetic data, infrastructure as code for three clouds, and a step-by-step implementation
guide. The client's team implements it; the guide walks them through every step.

Contact: hexperformance@hex.com

About the architect: see [consulting/](consulting/) for certifications, past programs by industry and services.

One-page overview of this package: [showcase/index.html](showcase/index.html).

> All data in `data/dummy/` is synthetic. Names use example.com addresses and 555-01xx numbers.
> Policy wordings are invented for the demo and are not real insurance contracts.

## What it does

An adjuster opens a new claim. ClaimPilot:

1. **Redacts** emails, phone, card and ID numbers from the description.
2. **Retrieves** the policy clauses that apply (local TF-IDF in dev, Azure AI Search hybrid search in test and prod).
3. **Scores risk with rules**: outside policy term, late report, new policy, over limit, possible duplicate.
4. **Routes** to a fast or a reasoning model by amount and risk, with fallback between deployments. If the Azure lane goes down, Front Door moves traffic to the AWS lane running Claude on Bedrock.
5. **Recommends** approve, refer or decline_review with cited clauses and a short rationale.
6. **Applies guardrails**: JSON schema, citations must match retrieved clauses, declines and large or risky claims always go to a person.
7. **Audits** every decision (hashes, model, guardrail notes) to write-once storage.
8. **Evaluates** nightly on Google Cloud: Gemini gives an independent second opinion; results land in BigQuery.

## Run it in two minutes (no cloud account needed)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt fastapi pydantic uvicorn
PYTHONPATH=src python -m claimpilot            # batch over 41 synthetic claims, mock model
pytest -q                                       # 10 tests, offline
PYTHONPATH=src uvicorn claimpilot.api:app --reload   # POST /claims/assess, GET /healthz
```

## Layout

```
architecture/         decisions (ADR summary)
config/               dev.toml (offline) · test.toml · prod.toml · aws-standby.toml
data/dummy/           synthetic claims, policies and policy wordings
scripts/              generate_dummy_data.py · index_policy_clauses.py · evaluate_with_gemini.py
src/claimpilot/       pipeline, guardrails, router, providers (mock, Azure OpenAI, Bedrock, Vertex)
tests/                offline test suite
infra/terraform/      azure/ (primary + Front Door) · aws/ (warm standby) · gcp/ (analytics + eval)
.github/workflows/    CI: lint, tests, terraform validate, build once and push to ACR and ECR
docs/                 IMPLEMENTATION_GUIDE.md
consulting/           about the architect: certifications, programs and services
showcase/             one-page overview of the package (index.html)
```

## Going to production

Production is a config change plus one adapter: implement `sources.WarehouseSource` against your
system of record, set `APP_ENV=prod`, and follow Part 7 of the implementation guide (hardening and go-live checklist).
