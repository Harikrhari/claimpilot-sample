# Architecture decisions (ADR summary)

| # | Decision | Why | Trade-off |
|---|----------|-----|-----------|
| 1 | Azure is the primary runtime (Container Apps, Azure OpenAI, AI Search, Key Vault) | Regulated workloads stay inside one tenant with Entra ID, private endpoints and Microsoft compliance coverage | Azure model catalogue and regional quota set the pace for new models |
| 2 | AWS runs a warm standby lane with Claude on Amazon Bedrock | A second cloud and a second model family survive a regional or provider outage; Front Door fails over on health probes | Two registries and two IAM models to maintain |
| 3 | Google Cloud hosts analytics (BigQuery) and an independent Gemini evaluator | Evaluation by a different model family catches blind spots; BigQuery is cheap for append-only decision logs | A third set of credentials; evaluation runs offline, not in the request path |
| 4 | Rules decide risk signals; the model only reasons over coverage | Signals such as duplicates and late reports must be explainable and stable for auditors | Rules need upkeep when products change |
| 5 | The model never makes a final decision; declines and large claims always go to a person | Keeps a human accountable for adverse outcomes and meets fair-treatment rules | Lower straight-through rate on day one |
| 6 | Citations are checked against the clauses actually retrieved | Stops invented clause numbers reaching an adjuster | A correct but unretrieved clause is dropped and the claim is referred |
| 7 | PII is redacted before any model call; the audit trail stores hashes | Limits data sent to model endpoints and keeps logs free of raw personal data | Some context (names of places, people) is lost to the model |
| 8 | One container image, config per environment (dev/test/prod, aws-standby) | The same code runs on synthetic data and real data; going live is a config change and an adapter | Production adapter (sources.WarehouseSource) is the client's to implement |
| 9 | No API keys: managed identity, IAM roles, service accounts, GitHub OIDC | Nothing to leak or rotate by hand | More setup steps on day one |
