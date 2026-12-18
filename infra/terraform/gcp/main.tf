resource "google_project_service" "apis" {
  for_each           = toset(["bigquery.googleapis.com", "aiplatform.googleapis.com", "storage.googleapis.com"])
  service            = each.key
  disable_on_destroy = false
}

# Analytics: every assessment (no raw PII) lands here for dashboards and drift checks.
resource "google_bigquery_dataset" "claims" {
  dataset_id                 = "${var.prefix}_claimpilot"
  location                   = var.dataset_location
  delete_contents_on_destroy = false
  depends_on                 = [google_project_service.apis]
}

resource "google_bigquery_table" "assessments" {
  dataset_id          = google_bigquery_dataset.claims.dataset_id
  table_id            = "assessments"
  deletion_protection = true
  time_partitioning {
    type  = "DAY"
    field = "assessed_at"
  }
  schema = jsonencode([
    { name = "assessed_at", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "claim_id", type = "STRING", mode = "REQUIRED" },
    { name = "product", type = "STRING" },
    { name = "amount", type = "NUMERIC" },
    { name = "recommendation", type = "STRING" },
    { name = "cited_clauses", type = "STRING", mode = "REPEATED" },
    { name = "risk_score", type = "FLOAT" },
    { name = "signals", type = "STRING", mode = "REPEATED" },
    { name = "model", type = "STRING" },
    { name = "human_review", type = "BOOLEAN" },
    { name = "evaluator_agrees", type = "BOOLEAN" },
    { name = "evaluator_note", type = "STRING" },
  ])
}

resource "google_storage_bucket" "eval" {
  name                        = "${var.project_id}-${var.prefix}-claimpilot-eval"
  location                    = var.dataset_location
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  versioning { enabled = true }
  depends_on = [google_project_service.apis]
}

# Service account for the nightly evaluation job (Gemini as an independent second opinion).
resource "google_service_account" "eval" {
  account_id   = "${var.prefix}-cp-eval"
  display_name = "ClaimPilot evaluation"
}

resource "google_project_iam_member" "eval_vertex" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.eval.email}"
}

resource "google_bigquery_dataset_iam_member" "eval_writer" {
  dataset_id = google_bigquery_dataset.claims.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.eval.email}"
}

resource "google_project_iam_member" "eval_jobs" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.eval.email}"
}

resource "google_storage_bucket_iam_member" "eval_bucket" {
  bucket = google_storage_bucket.eval.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.eval.email}"
}
