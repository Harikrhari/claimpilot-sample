output "bigquery_table" { value = "${var.project_id}.${google_bigquery_dataset.claims.dataset_id}.${google_bigquery_table.assessments.table_id}" }
output "eval_service_account" { value = google_service_account.eval.email }
output "eval_bucket" { value = google_storage_bucket.eval.name }
