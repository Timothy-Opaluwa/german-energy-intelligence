output "bucket_name" {
  description = "Bronze storage bucket"
  value       = google_storage_bucket.bronze.name
}

output "bucket_uri" {
  description = "Bronze storage URI"
  value       = "gs://${google_storage_bucket.bronze.name}"
}

output "raw_dataset_id" {
  description = "BigQuery raw dataset"
  value       = google_bigquery_dataset.raw.dataset_id
}

output "analytics_dataset_id" {
  description = "BigQuery analytics dataset"
  value       = google_bigquery_dataset.analytics.dataset_id
}

output "region" {
  description = "Infrastructure location"
  value       = var.region
}
