variable "subscription_id" { type = string }
variable "prefix" {
  type        = string
  description = "Short lowercase name used in every resource, e.g. cpdemo"
}
variable "location" {
  type    = string
  default = "eastus2"
}
variable "image" {
  type        = string
  description = "Container image for the ClaimPilot API, e.g. <acr>.azurecr.io/claimpilot:0.1.0"
}
variable "openai_fast_model" {
  type        = object({ name = string, version = string })
  description = "A fast, low-cost chat model available in your region"
}
variable "openai_reasoning_model" {
  type        = object({ name = string, version = string })
  description = "A stronger reasoning model available in your region"
}
variable "openai_embedding_model" {
  type        = object({ name = string, version = string })
  description = "Embedding model used by Azure AI Search for policy clauses"
}
variable "aws_standby_hostname" {
  type        = string
  default     = ""
  description = "Hostname of the AWS App Runner standby service (output of the aws root). Empty disables failover."
}
variable "audit_retention_days" {
  type    = number
  default = 2555 # about 7 years; set to your records policy
}
variable "tags" {
  type    = map(string)
  default = { workload = "claimpilot", data = "synthetic-until-go-live" }
}
