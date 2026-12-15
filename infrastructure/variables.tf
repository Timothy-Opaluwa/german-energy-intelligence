variable "project_id" {
  description = "Google Cloud project ID"
  type        = string
}

variable "region" {
  description = "Google Cloud resource location"
  type        = string
  default     = "europe-west3"
}

variable "bucket_name" {
  description = "Cloud Storage bucket for energy data"
  type        = string
}

variable "raw_dataset_id" {
  description = "BigQuery raw dataset"
  type        = string
  default     = "german_energy_raw"
}

variable "analytics_dataset_id" {
  description = "BigQuery analytics dataset"
  type        = string
  default     = "german_energy_analytics"
}
