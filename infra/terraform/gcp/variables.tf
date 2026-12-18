variable "project_id" { type = string }
variable "region" {
  type    = string
  default = "us-central1"
}
variable "prefix" { type = string }
variable "dataset_location" {
  type    = string
  default = "US"
}
