# Deployment Guide

Complete guide for deploying the Flask AWS Backend application to AWS.

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI configured
- Terraform 1.5+ installed
- Docker installed
- GitHub repository set up

## Environment Configuration

### GitHub Secrets

Configure the following secrets in your GitHub repository:

```
AWS_ACCESS_KEY_ID         - AWS access key
AWS_SECRET_ACCESS_KEY     - AWS secret key
DB_USERNAME               - RDS database username
DB_PASSWORD               - RDS database password
S3_BUCKET_NAME            - S3 bucket name for application storage
```

### Terraform Variables

Create a `terraform/terraform.tfvars` file (not committed to git):

```hcl
aws_region          = "us-east-1"
environment         = "production"
db_username         = "dbadmin"
db_password         = "secure-password"
s3_bucket_name      = "my-app-bucket"
db_instance_class   = "db.t3.micro"
redis_node_type     = "cache.t3.micro"
```

## Infrastructure Deployment

### 1. Initialize Terraform

```bash
cd terraform
terraform init
```

### 2. Create S3 Backend (First Time Only)

Create an S3 bucket for Terraform state:

```bash
aws s3 mb s3://your-terraform-state-bucket --region us-east-1
```

Update `terraform/main.tf` backend configuration with your bucket name.

### 3. Plan Infrastructure

```bash
terraform plan -var-file=terraform.tfvars
```

Review the plan to ensure all resources are correct.

### 4. Apply Infrastructure

```bash
terraform apply -var-file=terraform.tfvars
```

This will create:
- VPC with public and private subnets
- RDS PostgreSQL database
- ElastiCache Redis cluster
- S3 buckets
- ECS Fargate cluster
- Lambda functions
- API Gateway
- CloudWatch logs and alarms
- IAM roles and policies
- Security groups

### 5. Note Outputs

After apply, Terraform will output important values:

```
alb_dns_name     = "my-alb-123456.us-east-1.elb.amazonaws.com"
api_gateway_url  = "https://abc123.execute-api.us-east-1.amazonaws.com"
db_endpoint      = "mydb.abc123.us-east-1.rds.amazonaws.com:5432"
redis_endpoint   = "myredis.abc123.0001.use1.cache.amazonaws.com"
```

Save these values for application configuration.

## Application Deployment

### Option 1: Automated Deployment (GitHub Actions)

Push to the `main` branch to trigger automatic deployment:

```bash
git push origin main
```

The CI/CD pipeline will:
1. Run tests and linting
2. Build Docker image
3. Push to ECR
4. Update ECS service
5. Deploy Lambda functions

### Option 2: Manual Deployment

#### Build and Push Docker Image

```bash
# Get AWS account ID
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com

# Build image
docker build -t flask-aws-backend .

# Tag image
docker tag flask-aws-backend:latest \
  ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/flask-aws-backend:latest

# Push image
docker push ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/flask-aws-backend:latest
```

#### Update ECS Service

```bash
aws ecs update-service \
  --cluster production-flask-cluster \
  --service production-flask-service \
  --force-new-deployment \
  --region us-east-1
```

#### Deploy Lambda Functions

```bash
# Package and deploy each function
for func in api_handler image_processor scheduled_task; do
  cd lambda/${func}
  pip install -r requirements.txt -t .
  zip -r function.zip .
  aws lambda update-function-code \
    --function-name production-${func} \
    --zip-file fileb://function.zip \
    --region us-east-1
  cd ../..
done
```

## Database Migrations

### Run Migrations on ECS

1. Connect to ECS task via AWS Systems Manager:

```bash
aws ecs execute-command \
  --cluster production-flask-cluster \
  --task <task-id> \
  --container flask-app \
  --interactive \
  --command "/bin/bash"
```

2. Run migrations inside container:

```bash
flask db upgrade
```

### Alternative: Run from Local with Bastion

1. Create bastion host in public subnet
2. Set up SSH tunnel to RDS
3. Run migrations locally:

```bash
export DATABASE_URL="postgresql://user:pass@localhost:5432/db"
flask db upgrade
```

## DNS Configuration

### Set Up Custom Domain

1. Create Route 53 hosted zone
2. Create A record pointing to ALB:

```bash
aws route53 change-resource-record-sets \
  --hosted-zone-id <zone-id> \
  --change-batch file://dns-record.json
```

dns-record.json:
```json
{
  "Changes": [{
    "Action": "CREATE",
    "ResourceRecordSet": {
      "Name": "api.example.com",
      "Type": "A",
      "AliasTarget": {
        "HostedZoneId": "<alb-hosted-zone-id>",
        "DNSName": "<alb-dns-name>",
        "EvaluateTargetHealth": false
      }
    }
  }]
}
```

### SSL Certificate

1. Request certificate in ACM:

```bash
aws acm request-certificate \
  --domain-name api.example.com \
  --validation-method DNS \
  --region us-east-1
```

2. Add validation CNAME records to Route 53
3. Wait for certificate validation
4. Update ALB listener to use HTTPS

## Monitoring Setup

### CloudWatch Dashboards

Create a dashboard to monitor key metrics:

```bash
aws cloudwatch put-dashboard \
  --dashboard-name ProductionDashboard \
  --dashboard-body file://dashboard.json
```

### Alarms

Key alarms are created by Terraform:
- High CPU utilization
- High memory utilization
- Database connection count
- Lambda errors
- API Gateway 5xx errors

### Log Insights Queries

Example queries for CloudWatch Logs:

```
# Error logs
fields @timestamp, @message
| filter @message like /ERROR/
| sort @timestamp desc
| limit 100

# API response times
fields @timestamp, duration
| filter @message like /API/
| stats avg(duration), max(duration), min(duration)
```

## Scaling Configuration

### Auto Scaling

ECS services are configured with auto-scaling based on CPU/memory:

```bash
# Update auto-scaling settings
aws application-autoscaling put-scaling-policy \
  --service-namespace ecs \
  --resource-id service/production-flask-cluster/production-flask-service \
  --scalable-dimension ecs:service:DesiredCount \
  --policy-name cpu-scaling \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration file://scaling-policy.json
```

### Database Scaling

Upgrade RDS instance class:

```bash
cd terraform
terraform apply -var="db_instance_class=db.t3.small"
```

## Backup and Recovery

### Database Backups

RDS automatically creates daily backups:
- Retention period: 7 days
- Backup window: 03:00-04:00 UTC

Manual snapshot:

```bash
aws rds create-db-snapshot \
  --db-instance-identifier production-postgres-db \
  --db-snapshot-identifier manual-snapshot-$(date +%Y%m%d)
```

### Restore from Backup

```bash
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier restored-db \
  --db-snapshot-identifier <snapshot-id>
```

## Rollback Procedures

### Application Rollback

```bash
# Revert to previous image
docker pull ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/flask-aws-backend:<previous-tag>
docker tag ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/flask-aws-backend:<previous-tag> \
  ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/flask-aws-backend:latest
docker push ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/flask-aws-backend:latest

# Force new deployment
aws ecs update-service \
  --cluster production-flask-cluster \
  --service production-flask-service \
  --force-new-deployment
```

### Infrastructure Rollback

```bash
cd terraform
git checkout <previous-commit>
terraform apply -var-file=terraform.tfvars
```

## Security Best Practices

1. Use AWS Secrets Manager for sensitive data
2. Enable VPC Flow Logs
3. Enable GuardDuty
4. Use AWS WAF with API Gateway
5. Enable CloudTrail for audit logs
6. Rotate credentials regularly
7. Use least privilege IAM policies
8. Enable MFA for AWS console access

## Troubleshooting

### ECS Tasks Not Starting

```bash
# Check service events
aws ecs describe-services \
  --cluster production-flask-cluster \
  --services production-flask-service

# Check task logs
aws logs tail /ecs/production --follow
```

### Lambda Function Errors

```bash
# View function logs
aws logs tail /aws/lambda/production-api-handler --follow

# Check function configuration
aws lambda get-function-configuration \
  --function-name production-api-handler
```

### Database Connection Issues

```bash
# Check security group rules
aws ec2 describe-security-groups \
  --group-ids <rds-security-group-id>

# Test connectivity from ECS task
aws ecs execute-command \
  --cluster production-flask-cluster \
  --task <task-id> \
  --container flask-app \
  --interactive \
  --command "psql -h <db-endpoint> -U <username> -d <dbname>"
```

## Cost Optimization

1. Use Reserved Instances for RDS in production
2. Enable S3 lifecycle policies
3. Use CloudWatch Logs retention policies
4. Right-size ECS tasks based on metrics
5. Use Fargate Spot for non-critical workloads
6. Enable S3 Intelligent-Tiering

## Support

For deployment issues, check:
- CloudWatch Logs
- GitHub Actions workflow logs
- AWS Health Dashboard
- Terraform state for infrastructure issues
