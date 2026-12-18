output "standby_hostname" {
  value       = aws_lb.alb.dns_name
  description = "Point a DNS name covered by certificate_arn at this, then pass that name to the azure root as aws_standby_hostname"
}
output "ecr_repository_url" { value = aws_ecr_repository.app.repository_url }
output "audit_bucket" { value = aws_s3_bucket.audit.bucket }
