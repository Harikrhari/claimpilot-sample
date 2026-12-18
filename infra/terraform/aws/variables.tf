variable "prefix" { type = string }
variable "region" {
  type    = string
  default = "us-east-1"
}
variable "vpc_id" { type = string }
variable "public_subnet_ids" { type = list(string) }
variable "private_subnet_ids" { type = list(string) }
variable "certificate_arn" {
  type        = string
  description = "ACM certificate for the standby hostname"
}
variable "image" {
  type        = string
  description = "ECR image URI for ClaimPilot (same image as Azure, pushed to both registries)"
}
variable "bedrock_model_fast" {
  type        = string
  description = "Claude model id or inference profile enabled in this account, fast tier"
}
variable "bedrock_model_reasoning" {
  type        = string
  description = "Claude model id or inference profile enabled in this account, reasoning tier"
}
variable "desired_count" {
  type        = number
  default     = 1 # warm standby; raise during a failover
}
variable "audit_retention_days" {
  type    = number
  default = 2555
}
variable "tags" {
  type    = map(string)
  default = { workload = "claimpilot", role = "standby" }
}
