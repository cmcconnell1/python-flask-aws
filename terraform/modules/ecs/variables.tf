variable "environment" { type = string }
variable "vpc_id" { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "public_subnet_ids" { type = list(string) }
variable "db_host" { type = string }
variable "db_name" { type = string }
variable "db_username" { type = string; sensitive = true }
variable "db_password" { type = string; sensitive = true }
variable "redis_endpoint" { type = string }
variable "s3_bucket_name" { type = string }
variable "database_credentials_arn" { type = string; sensitive = true }
variable "app_secrets_arn" { type = string; sensitive = true }
