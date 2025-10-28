output "oidc_provider_arn" {
  description = "ARN of the GitHub OIDC provider"
  value       = aws_iam_openid_connect_provider.github.arn
}

output "development_role_arn" {
  description = "ARN of the GitHub Actions role for development"
  value       = aws_iam_role.github_actions_development.arn
}

output "staging_role_arn" {
  description = "ARN of the GitHub Actions role for staging"
  value       = aws_iam_role.github_actions_staging.arn
}

output "production_role_arn" {
  description = "ARN of the GitHub Actions role for production"
  value       = aws_iam_role.github_actions_production.arn
}

output "deploy_policy_arn" {
  description = "ARN of the deployment policy"
  value       = aws_iam_policy.github_actions_deploy.arn
}
