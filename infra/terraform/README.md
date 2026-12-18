# Infrastructure as code

Three independent Terraform roots, one per cloud, so each team can own its own state.
Apply in this order: `gcp` (analytics), `aws` (standby lane), then `azure` (primary, plus Front Door,
which needs the AWS standby hostname as an input).

Every root uses a remote backend you configure by copying `backend.tf.example` to `backend.tf` in each folder and replacing the dummy values (kept as an example on purpose, so CI can validate with `init -backend=false`)
and takes all names through variables. Nothing here creates API keys: workloads use managed
identities, IAM roles and service accounts.
