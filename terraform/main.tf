terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket = "your-terraform-state-bucket"
    key    = "flask-app/terraform.tfstate"
    region = "us-east-1"
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "FlaskAWSBackend"
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}

# VPC Module
module "vpc" {
  source = "./modules/vpc"

  environment         = var.environment
  vpc_cidr            = var.vpc_cidr
  availability_zones  = var.availability_zones
  private_subnet_cidrs = var.private_subnet_cidrs
  public_subnet_cidrs  = var.public_subnet_cidrs
}

# RDS Module
module "rds" {
  source = "./modules/rds"

  environment           = var.environment
  vpc_id                = module.vpc.vpc_id
  private_subnet_ids    = module.vpc.private_subnet_ids
  db_name               = var.db_name
  db_username           = var.db_username
  db_password           = var.db_password
  db_instance_class     = var.db_instance_class
  allocated_storage     = var.db_allocated_storage
}

# ElastiCache Module
module "elasticache" {
  source = "./modules/elasticache"

  environment        = var.environment
  vpc_id             = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids
  node_type          = var.redis_node_type
  num_cache_nodes    = var.redis_num_nodes
}

# S3 Module
module "s3" {
  source = "./modules/s3"

  environment = var.environment
  bucket_name = var.s3_bucket_name
}

# Secrets Manager Module
module "secrets" {
  source = "./modules/secrets"

  environment    = var.environment
  db_username    = var.db_username
  db_password    = var.db_password
  db_host        = module.rds.db_endpoint
  db_name        = var.db_name
  secret_key     = var.secret_key
  jwt_secret_key = var.jwt_secret_key
}

# Lambda Module
module "lambda" {
  source = "./modules/lambda"

  environment    = var.environment
  vpc_id         = module.vpc.vpc_id
  subnet_ids     = module.vpc.private_subnet_ids
  s3_bucket_name = module.s3.bucket_name
  s3_bucket_arn  = module.s3.bucket_arn
}

# ECS Module (for containerized Flask app)
module "ecs" {
  source = "./modules/ecs"

  environment               = var.environment
  vpc_id                    = module.vpc.vpc_id
  private_subnet_ids        = module.vpc.private_subnet_ids
  public_subnet_ids         = module.vpc.public_subnet_ids
  db_host                   = module.rds.db_endpoint
  db_name                   = var.db_name
  db_username               = var.db_username
  db_password               = var.db_password
  redis_endpoint            = module.elasticache.redis_endpoint
  s3_bucket_name            = module.s3.bucket_name
  database_credentials_arn  = module.secrets.database_credentials_arn
  app_secrets_arn           = module.secrets.app_secrets_arn
}

# API Gateway Module
module "api_gateway" {
  source = "./modules/api_gateway"

  environment             = var.environment
  lambda_api_handler_arn  = module.lambda.api_handler_function_arn
  lambda_api_handler_name = module.lambda.api_handler_function_name
}

# CloudWatch Module
module "cloudwatch" {
  source = "./modules/cloudwatch"

  environment       = var.environment
  ecs_cluster_name  = module.ecs.cluster_name
  ecs_service_name  = module.ecs.service_name
  rds_instance_id   = module.rds.db_instance_id
}

# GitHub OIDC Module
module "github_oidc" {
  source = "./modules/github_oidc"

  github_org             = var.github_org
  github_repo            = var.github_repo
  terraform_state_bucket = var.terraform_state_bucket
  secrets_policy_arn     = module.secrets.github_actions_secrets_policy_arn
}
