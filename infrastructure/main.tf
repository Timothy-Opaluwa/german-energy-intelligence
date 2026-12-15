locals {
  labels = {
    project     = "german-energy-intelligence"
    environment = "dev"
    domain      = "energy"
    managed_by  = "terraform"
  }
}

resource "google_storage_bucket" "bronze" {
  name                        = var.bucket_name
  project                     = var.project_id
  location                    = var.region
  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = false

  labels = local.labels
}

resource "google_bigquery_dataset" "raw" {
  project                    = var.project_id
  dataset_id                 = var.raw_dataset_id
  friendly_name              = "German Energy Raw"
  description                = "Raw SMARD and DWD observations"
  location                   = var.region
  delete_contents_on_destroy = false

  labels = local.labels
}

resource "google_bigquery_dataset" "analytics" {
  project                    = var.project_id
  dataset_id                 = var.analytics_dataset_id
  friendly_name              = "German Energy Analytics"
  description                = "Transformed energy and weather analytical models"
  location                   = var.region
  delete_contents_on_destroy = false

  labels = local.labels
}
