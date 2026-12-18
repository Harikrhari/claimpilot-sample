# ClaimPilot implementation guide

Step-by-step instructions for your team to implement the ClaimPilot sample on Azure, AWS and Google Cloud, test it with synthetic data, switch to real data and harden it for production. Architecture and code by Harikrishnan Rajaram (hexperformance@hex.com). Your team owns the implementation.

## How to use this guide

- **Who it's for:** a cloud engineer, a Python developer and a data or AI engineer working together. One person can do it with access to all three clouds.
- **What you start with:** the `sample-package` code folder. Every command below runs from its root.
- **Order:** follow the parts in order. Each part ends with a check that tells you it worked before you move on.
- **Data:** everything runs on synthetic data until Part 8. No real customer data is needed to build and test the system.

| Part | What you do | Result |
|---|---|---|
| 1 | Prerequisites | Accounts, roles, tools and model access ready |
| 2 | Run locally | Pipeline and tests pass on your laptop with no cloud |
| 3 | Google Cloud | BigQuery table and evaluation account |
| 4 | AWS | Warm standby lane with Claude on Bedrock |
| 5 | Azure | Primary runtime, Azure OpenAI, AI Search, Front Door |
| 6 | Configure and deploy | Image in both registries, clause index built, CI connected |
| 7 | Test with synthetic data | Smoke, guardrail, failover and evaluation tests pass |
| 8 | Swap in real data | Real claims and policy wordings, shadow mode |
| 9 | Harden for production | Go-live checklist complete |
| 10 | Operate | Runbooks for failover, model changes and monitoring |

## Part 1. Prerequisites

### Accounts and permissions

- **Azure:** a subscription where you are Owner, or Contributor plus User Access Administrator (Terraform creates role assignments). Register providers once: `Microsoft.App`, `Microsoft.CognitiveServices`, `Microsoft.Search`, `Microsoft.Cdn`, `Microsoft.OperationalInsights`.
- **AWS:** an account with permission to create IAM roles, ECS, ELB, S3 and ECR. A VPC with two public and two private subnets (private subnets need a NAT gateway or VPC endpoints for ECR, S3, CloudWatch Logs and Bedrock).
- **Google Cloud:** a project where you have Owner, or the BigQuery Admin, Storage Admin, Service Account Admin and Project IAM Admin roles. Billing enabled.
- **DNS:** a domain you control for the AWS standby hostname, for example `standby.claims.example.com`, with an ACM certificate for it in the AWS region you use.

### Model access

- **Azure OpenAI:** choose a fast chat model, a reasoning chat model and an embedding model that your region offers, and confirm you have quota for each. Note the model name and version; Terraform needs them.
- **Amazon Bedrock:** in the Bedrock console, confirm that the Claude models you plan to use are available to your account in your region. Anthropic models can ask for a one-time use-case form. Note the model ids or inference profile ids for a fast and a reasoning tier.
- **Vertex AI:** pick a Gemini model for evaluation. Terraform enables the Vertex AI API.

### Tools on your workstation

| Tool | Version | Check |
|---|---|---|
| Python | 3.11 or newer | `python --version` |
| Terraform | 1.6 or newer | `terraform version` |
| Azure CLI | current | `az version` |
| AWS CLI | v2 | `aws --version` |
| Google Cloud CLI | current | `gcloud version` |
| Docker | current | `docker version` |

**Check:** you can run `az account show`, `aws sts get-caller-identity` and `gcloud config get-value project` and each shows the right account.

## Part 2. Run locally with synthetic data

1. Create a virtual environment and install the local dependencies:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt fastapi pydantic uvicorn
```

2. Regenerate the synthetic data if you want a different size or seed (optional):

```bash
python scripts/generate_dummy_data.py --claims 40 --seed 7
```

3. Run the batch over all synthetic claims with the offline mock model:

```bash
PYTHONPATH=src python -m claimpilot
```

4. Run the test suite:

```bash
pytest -q
```

5. Start the API and send one claim:

```bash
PYTHONPATH=src uvicorn claimpilot.api:app --reload
curl -s localhost:8000/claims/assess -H 'content-type: application/json' -d '{
  "claim_id":"CLM-DEMO1","policy_id":"POL-AU-00007","product":"auto",
  "loss_date":"2026-11-20","reported_date":"2026-11-21","amount":900,
  "description":"Windshield cracked by road debris. Email me at x.y@example.com"}'
```

**Check:** the batch prints 41 claims with a summary line, `pytest` reports 10 passed, and the API returns `"recommendation": "approve"` citing `AUTO-1.2` with `pii_redacted:EMAIL=1` in `guardrail_notes`.

What you just saw: the mock provider stands in for the model so the whole pipeline (redaction, retrieval, rules, routing, guardrails, audit) runs offline. Everything after this swaps the mock for real cloud services without changing pipeline code.

## Part 3. Set up Google Cloud (analytics and evaluation)

1. Configure the remote state backend. Create a GCS bucket for Terraform state and add `infra/terraform/gcp/backend.tf`:

```hcl
terraform {
  backend "gcs" {
    bucket = "<your-tf-state-bucket>"
    prefix = "claimpilot/gcp"
  }
}
```

2. Copy and fill the variables:

```bash
cd infra/terraform/gcp
cp terraform.tfvars.example terraform.tfvars   # set project_id, region, prefix
gcloud auth application-default login
terraform init && terraform plan -out plan.out && terraform apply plan.out
```

3. Record the outputs: `bigquery_table`, `eval_service_account`, `eval_bucket`.

**Check:** `bq show <bigquery_table>` shows the `assessments` table partitioned by `assessed_at`.

## Part 4. Set up AWS (warm standby lane)

1. Add `infra/terraform/aws/backend.tf` with an S3 backend (bucket, key `claimpilot/aws`, region, `use_lockfile = true`).
2. Fill the variables:

```bash
cd infra/terraform/aws
cp terraform.tfvars.example terraform.tfvars
# set prefix, region, vpc_id, subnet ids, certificate_arn, bedrock_model_fast, bedrock_model_reasoning
terraform init
```

3. Create the registry first, because the service needs an image in it:

```bash
terraform apply -target=aws_ecr_repository.app
```

4. Build and push the image (from the package root):

```bash
ECR=$(terraform -chdir=infra/terraform/aws output -raw ecr_repository_url)
aws ecr get-login-password | docker login --username AWS --password-stdin ${ECR%/*}
docker build -t $ECR:0.1.0 . && docker push $ECR:0.1.0
```

5. Set `image = "<ECR>:0.1.0"` in `terraform.tfvars`, then apply everything:

```bash
terraform -chdir=infra/terraform/aws apply
```

6. Create a DNS record for your standby hostname (CNAME to the `standby_hostname` output). It must match the ACM certificate.

**Check:** `curl https://standby.claims.example.com/healthz` returns `{"status":"ok","env":"test"}`. The task logs in CloudWatch show no errors.

## Part 5. Set up Azure (primary runtime and global entry)

1. Add `infra/terraform/azure/backend.tf` with an `azurerm` backend (resource group, storage account, container, key `claimpilot/azure`).
2. Register resource providers once:

```bash
for p in Microsoft.App Microsoft.CognitiveServices Microsoft.Search Microsoft.Cdn Microsoft.OperationalInsights; do
  az provider register --namespace $p
done
```

3. Fill the variables:

```bash
cd infra/terraform/azure
cp terraform.tfvars.example terraform.tfvars
# set subscription_id, prefix, location, the three model name/version pairs,
# and aws_standby_hostname = "standby.claims.example.com"
terraform init
```

4. Create the registry first, then build and push the same image to it:

```bash
terraform apply -target=azurerm_container_registry.acr
ACR=$(terraform output -raw acr_login_server)
az acr login --name ${ACR%%.*}
cd ../../.. && docker tag $ECR:0.1.0 $ACR/claimpilot:0.1.0 && docker push $ACR/claimpilot:0.1.0
```

5. Set `image = "<ACR>/claimpilot:0.1.0"` in `terraform.tfvars` and apply everything:

```bash
terraform -chdir=infra/terraform/azure apply
```

This creates the resource group, Log Analytics, a user-assigned identity, ACR, Key Vault, Azure OpenAI with three deployments (fast, reasoning, embedding), AI Search, the audit storage account with an unlocked immutability policy, the Container App and Front Door with Azure as priority 1 and AWS as priority 2.

**Check:** `curl $(terraform -chdir=infra/terraform/azure output -raw front_door_url)/healthz` returns status ok. Front Door can take several minutes to start serving after the first apply.

## Part 6. Configure, deploy and index

### 6.1 Build the policy clause index

Give yourself the **Search Service Contributor** and **Search Index Data Contributor** roles on the search service, and **Cognitive Services OpenAI User** on the Azure OpenAI account. Then:

```bash
pip install -r requirements.txt
export AZURE_SEARCH_ENDPOINT=$(terraform -chdir=infra/terraform/azure output -raw search_endpoint)
export AZURE_OPENAI_ENDPOINT=$(terraform -chdir=infra/terraform/azure output -raw openai_endpoint)
export AZURE_OPENAI_EMBEDDING_DEPLOYMENT=embedding
python scripts/index_policy_clauses.py --wordings data/dummy/policy_wordings --dimensions <your model's dimensions>
```

**Check:** the script prints `Indexed 18 clauses into policy-clauses`.

### 6.2 Connect CI with OIDC (no stored cloud secrets)

1. Azure: create an Entra app registration with a federated credential for your GitHub repository and branch `main`. Give it AcrPush on the registry.
2. AWS: create an IAM role trusted by `token.actions.githubusercontent.com` for your repository, with ECR push rights.
3. In GitHub repository variables set `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `ACR_NAME`, `AWS_DEPLOY_ROLE_ARN`, `AWS_REGION`, `ECR_REPOSITORY_URL`.
4. Push to `main`. The workflow lints, runs the offline tests, validates all three Terraform roots, builds one image and pushes it to both registries.

**Check:** the workflow is green and both registries hold an image tagged with the commit hash.

### 6.3 Roll out a new image

Set the new tag in both `terraform.tfvars` files and apply Azure and AWS. Keep both lanes on the same tag at all times.

## Part 7. Test with synthetic data

Run these against the Front Door URL with `APP_ENV=test` (already set on both lanes).

1. **Smoke test:** send the demo claim from Part 2. Expect `approve`, citing `AUTO-1.2`, with `model` set to `azure_openai_fast`.
2. **Exclusion test:** send a home claim whose description says the river overflowed and flooded the ground floor. Expect `decline_review`, citing `HOME-3.1`, with `human_review: true`.
3. **Threshold test:** send a home claim for 50,000. Expect `human_review: true` with `amount_over_review_threshold` in `guardrail_notes`.
4. **Redaction test:** include an email and phone number in the description. Expect `pii_redacted` in `guardrail_notes`, and confirm the blob written to the `audit` container holds only hashes.
5. **Model fallback test:** temporarily set `AZURE_OPENAI_DEPLOYMENT_FAST` on the Container App to a name that does not exist. A low-value claim should now show `model: azure_openai_reasoning`. Set it back.
6. **Regional failover test:** scale the Container App to zero replicas (or stop the revision). Within a few minutes Front Door health probes mark Azure down and `/healthz` answers from the AWS lane (`env` is still `test`; check the AWS task logs). Scale back.
7. **Evaluation run:** on a machine or job running as the evaluation service account:

```bash
export GCP_PROJECT=<project> VERTEX_MODEL_EVAL=<gemini model> BQ_TABLE=<bigquery_table output>
APP_ENV=test python scripts/evaluate_with_gemini.py
```

**Check:** BigQuery shows one row per claim with `evaluator_agrees` filled. A healthy synthetic run has a high agreement rate; review every disagreement by hand before go-live.

## Part 8. Swap in real data

1. **Claims and policies:** implement `WarehouseSource.claims()` and `WarehouseSource.policies()` in `src/claimpilot/sources.py` against your system of record (for example a Databricks SQL warehouse, Azure SQL or your claims core API). Map your fields to the `Claim` and `Policy` shapes in `models.py`. Nothing else in the pipeline changes.
2. **Policy wordings:** convert your real wordings to one markdown file per product with headings in the form `## <PRODUCT>-<section>.<n> <title>`. Keep clause ids stable; adjusters will see them. Re-run Part 6.1 against the real wordings.
3. **Rules:** review the thresholds in the `[guardrails]` section of `config/prod.toml` (review amount, late report days, new policy days) with your claims and fraud teams.
4. **Shadow mode:** set `APP_ENV=prod` on a separate revision that receives a copy of new claims. Adjusters keep working as today and see ClaimPilot's recommendation alongside. Run for two to four weeks and track agreement, referral rate and time to decision in BigQuery.
5. **Data protection:** complete your privacy impact assessment before real data reaches any model endpoint. Confirm the data processing terms and regions for Azure OpenAI and Bedrock meet your obligations.

**Check:** shadow-mode agreement and referral rates meet the targets your business owner signed off.

## Part 9. Harden for production

- [ ] Private endpoints for Azure OpenAI, AI Search, Storage and Key Vault; set `public_network_access_enabled = false`.
- [ ] Container App on an internal environment behind Front Door Premium with Private Link; WAF policy with managed rules.
- [ ] AWS ALB restricted to Azure Front Door ranges (service tag AzureFrontDoor.Backend) and checks the `X-Azure-FDID` header.
- [ ] Narrow the Bedrock IAM policy to the exact model and inference profile ARNs.
- [ ] Lock the Azure immutability policy (`locked = true`) and switch S3 Object Lock to COMPLIANCE if your records policy requires it.
- [ ] Pin model versions in Terraform and Bedrock ids; change them only through Part 10.2.
- [ ] Review content filter settings on Azure OpenAI; consider Bedrock Guardrails on the AWS lane.
- [ ] Alerts: 5xx rate, p95 latency, provider fallback rate, human-review rate, evaluator agreement.
- [ ] Budgets and cost alerts on all three clouds; token quotas per deployment.
- [ ] Load test at twice expected peak; confirm autoscaling on both lanes.
- [ ] DR drill: repeat test 7.6 and record the time to fail over and back.
- [ ] Penetration test and security review of the API.
- [ ] Runbooks reviewed and on-call owners named.

## Part 10. Operate

### 10.1 Failover

Front Door fails over automatically. During a long Azure outage, raise `desired_count` on the AWS service. Fail back by restoring Azure; Front Door returns traffic when probes pass.

### 10.2 Change a model

1. Add the new deployment or model id in Terraform.
2. Run the evaluation (Part 7.7) with the new model on synthetic data and a sample of shadow traffic.
3. Compare agreement and referral rates with the current model in BigQuery.
4. Switch the environment variable, roll out, and keep the old deployment for one release in case you need to roll back.

### 10.3 What to watch

| Metric | Where | Why |
|---|---|---|
| Human-review rate | BigQuery | A sudden change means rules, data or model behaviour changed |
| Evaluator agreement | BigQuery | Falling agreement is an early sign of model drift |
| Fallback rate | Container App logs | Shows throttling or outages on the primary model |
| Ungrounded citations removed | Audit trail | Rising counts mean retrieval or prompts need attention |

## Appendix A. Environment variables

| Variable | Used by | Set where |
|---|---|---|
| `APP_ENV` | all | dev, test or prod |
| `CLAIMPILOT_CONFIG` | all | optional path to a config file (AWS lane uses `config/aws-standby.toml`) |
| `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT_FAST`, `AZURE_OPENAI_DEPLOYMENT_REASONING` | Azure provider | Container App (Terraform) |
| `AZURE_SEARCH_ENDPOINT`, `AZURE_SEARCH_INDEX` | retrieval | Container App (Terraform) |
| `AUDIT_BLOB_ACCOUNT_URL` | audit (Azure) | Container App (Terraform) |
| `BEDROCK_MODEL_ID_FAST`, `BEDROCK_MODEL_ID_REASONING`, `AWS_REGION` | Bedrock provider | ECS task (Terraform) |
| `AUDIT_BUCKET` | audit (AWS) | ECS task (Terraform) |
| `GCP_PROJECT`, `GCP_REGION`, `VERTEX_MODEL_EVAL`, `BQ_TABLE` | evaluation | evaluation job |

## Appendix B. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| 503 "No model provider available" | All providers in the route failed | Check deployment names, quotas and the identity's role assignments |
| Every claim is referred | Citations not in retrieved clauses, or invalid JSON | Check the index has the product's clauses; read `guardrail_notes` |
| `AuthorizationFailed` on Azure OpenAI | Role assignment not yet active | Wait a few minutes after apply; confirm `AZURE_CLIENT_ID` is set |
| Bedrock `AccessDeniedException` | Model not enabled or IAM too narrow | Enable the model in Bedrock; check the task role policy |
| Front Door returns 404 | Route still propagating | Wait several minutes after the first apply |

## Support

Questions about the architecture or code: hexperformance@hex.com.
