output "vpc_id" {
  description = "VPC ID"
  value       = module.vpc.vpc_id
}

output "alb_dns_name" {
  description = "DNS name of the Application Load Balancer"
  value       = module.ecs.alb_dns_name
}

output "db_endpoint" {
  description = "RDS database endpoint"
  value       = module.rds.db_endpoint
  sensitive   = true
}

output "redis_endpoint" {
  description = "Redis cluster endpoint"
  value       = module.elasticache.redis_endpoint
}

output "s3_bucket_name" {
  description = "S3 bucket name"
  value       = module.s3.bucket_name
}

output "api_gateway_url" {
  description = "API Gateway URL"
  value       = module.api_gateway.api_url
}

output "ecs_cluster_name" {
  description = "ECS cluster name"
  value       = module.ecs.cluster_name
}

output "lambda_functions" {
  description = "Lambda function ARNs"
  value = {
    api_handler      = module.lambda.api_handler_function_arn
    image_processor  = module.lambda.image_processor_function_arn
    scheduled_task   = module.lambda.scheduled_task_function_arn
  }
}

output "private_subnet_ids" {
  description = "List of private subnet IDs for ECS tasks"
  value       = join(",", module.vpc.private_subnet_ids)
}

output "public_subnet_ids" {
  description = "List of public subnet IDs for ALB"
  value       = join(",", module.vpc.public_subnet_ids)
}

output "app_security_group_id" {
  description = "Security group ID for application containers"
  value       = module.ecs.app_security_group_id
}

output "alb_security_group_id" {
  description = "Security group ID for Application Load Balancer"
  value       = module.ecs.alb_security_group_id
}

output "ecs_service_name" {
  description = "ECS service name"
  value       = module.ecs.service_name
}

output "ecr_repository_url" {
  description = "ECR repository URL for Docker images"
  value       = module.ecs.ecr_repository_url
}

output "database_credentials_arn" {
  description = "ARN of database credentials secret in Secrets Manager"
  value       = module.secrets.database_credentials_arn
  sensitive   = true
}

output "app_secrets_arn" {
  description = "ARN of application secrets in Secrets Manager"
  value       = module.secrets.app_secrets_arn
  sensitive   = true
}

output "github_actions_role_development" {
  description = "ARN of GitHub Actions IAM role for development"
  value       = module.github_oidc.development_role_arn
}

output "github_actions_role_staging" {
  description = "ARN of GitHub Actions IAM role for staging"
  value       = module.github_oidc.staging_role_arn
}

output "github_actions_role_production" {
  description = "ARN of GitHub Actions IAM role for production"
  value       = module.github_oidc.production_role_arn
}
