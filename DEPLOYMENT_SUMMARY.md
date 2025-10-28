# Deployment Summary

Complete overview of deployment capabilities for the Flask AWS Backend project.

## Platform Support

- **macOS** - Fully supported for local development
- **Linux** - Fully supported for local development and CI/CD
- **Windows** - Not supported (use WSL2 with Ubuntu)

## Deployment Options

### 1. Local Development

**Quick Start:**
```bash
./scripts/setup.sh
./scripts/run.sh
```

**Access:** http://localhost:5000

### 2. Automated AWS Deployment

Three deployment methods available:

#### A. GitHub Web Interface (Manual Trigger)

**Full Deployment:**
1. Go to GitHub → Actions tab
2. Select "Complete AWS Deployment"
3. Click "Run workflow"
4. Configure options:
   - Environment: production
   - Components: all
   - Auto-approve: true
5. Click "Run workflow"

**Infrastructure Only:**
- Workflow: "Deploy Infrastructure"
- Deploys: VPC, RDS, ElastiCache, S3, ECS, Lambda

**Application Only:**
- Workflow: "Deploy Application"
- Deploys: Docker image, ECS service, migrations

**Lambda Only:**
- Workflow: "Deploy Lambda Functions"
- Deploys: Serverless functions

#### B. Git Push (Automatic Trigger)

**Development Deployment:**
```bash
git push origin develop
# Automatically deploys to development environment
```

**Production Deployment:**
```bash
git push origin main
# Automatically deploys to production environment
```

#### C. Git Tags (Version-based)

**Create Release:**
```bash
git tag -a v1.0.0 -m "Release 1.0.0"
git push origin v1.0.0
# Triggers deployment pipeline
```

### 3. Manual AWS Deployment

**Using Terraform:**
```bash
cd terraform
terraform init
terraform plan
terraform apply
```

**Using AWS CLI:**
```bash
# Build and push
docker build -t flask-aws-backend .
docker push <ecr-repo>:latest

# Deploy
aws ecs update-service --force-new-deployment
```

## Deployment Workflows

### Infrastructure Deployment
- **File:** `.github/workflows/deploy-infrastructure.yml`
- **Deploys:** All AWS infrastructure via Terraform
- **Triggers:** Manual, push to main/develop, Terraform file changes
- **Features:**
  - Terraform plan/apply/destroy
  - State management in S3
  - Pull request preview
  - Auto-approval option

### Application Deployment
- **File:** `.github/workflows/deploy-application.yml`
- **Deploys:** Containerized Flask app to ECS
- **Triggers:** Manual, push to main/develop, app code changes, after infrastructure
- **Features:**
  - Docker build and push to ECR
  - Vulnerability scanning
  - ECS service update
  - Database migrations
  - Health checks
  - Automatic rollback

### Lambda Deployment
- **File:** `.github/workflows/deploy-lambda.yml`
- **Deploys:** AWS Lambda functions
- **Triggers:** Manual, Lambda code changes
- **Features:**
  - Package functions with dependencies
  - Deploy multiple functions
  - Version management
  - Function testing

### Complete Deployment
- **File:** `.github/workflows/deploy-complete.yml`
- **Deploys:** All components with orchestration
- **Triggers:** Manual only
- **Features:**
  - Component selection
  - Deployment orchestration
  - Smoke tests
  - Deployment reports
  - Rollback on failure
  - Deployment tagging

### Infrastructure Destruction
- **File:** `.github/workflows/destroy-infrastructure.yml`
- **Purpose:** Safely destroy environments
- **Triggers:** Manual with safety checks
- **Features:**
  - Production blocked
  - Confirmation required
  - Automatic backups
  - RDS snapshots
  - S3 data backup

## Deployment Architecture

### AWS Components

**Networking:**
- VPC with public/private subnets
- NAT Gateways for private subnet internet access
- Application Load Balancer
- Security Groups

**Compute:**
- ECS Fargate cluster
- Auto-scaling task definitions
- Lambda functions (3 types)

**Storage:**
- RDS PostgreSQL (managed database)
- ElastiCache Redis (managed cache)
- S3 buckets (object storage)

**Monitoring:**
- CloudWatch Logs
- CloudWatch Metrics
- CloudWatch Alarms
- X-Ray tracing (optional)

### Deployment Flow

```
Code Push
    ↓
GitHub Actions Triggered
    ↓
    ├── Run Tests
    ├── Build Docker Image
    ├── Security Scan
    └── Deploy Infrastructure (if changed)
    ↓
Deploy to ECS
    ↓
Run Migrations
    ↓
Health Checks
    ↓
Update Lambda
    ↓
Smoke Tests
    ↓
Success / Rollback
```

## Environment Strategy

### Development
- **Branch:** `develop`
- **Auto-deploy:** Yes
- **Approval:** None
- **Purpose:** Feature testing

### Staging
- **Branch:** `staging`
- **Auto-deploy:** Optional
- **Approval:** Manual
- **Purpose:** Pre-production validation

### Production
- **Branch:** `main`
- **Auto-deploy:** Configurable
- **Approval:** Optional
- **Purpose:** Live environment

## Required Secrets

Configure in GitHub Settings → Secrets:

```
AWS_ACCESS_KEY_ID          - AWS credentials
AWS_SECRET_ACCESS_KEY      - AWS credentials
TF_STATE_BUCKET           - Terraform state bucket
DB_USERNAME               - Database username
DB_PASSWORD               - Database password
S3_BUCKET_NAME            - Application S3 bucket
SLACK_WEBHOOK_URL         - Slack notifications (optional)
PRIVATE_SUBNET_IDS        - Subnet IDs for ECS tasks
APP_SECURITY_GROUP_ID     - Security group for app
```

## Monitoring

### GitHub Actions
- Real-time logs in Actions tab
- Email notifications on failure
- Slack notifications (if configured)

### AWS CloudWatch
```bash
# Application logs
aws logs tail /ecs/production --follow

# Lambda logs
aws logs tail /aws/lambda/production-api-handler --follow

# View dashboards
Open AWS Console → CloudWatch → Dashboards
```

### Health Checks
```bash
# API health
curl https://your-alb-url/api/v1/health

# Detailed health
curl https://your-alb-url/api/v1/health/detailed
```

## Rollback Procedures

### Automatic Rollback
Production deployments automatically rollback on:
- Health check failures
- Service instability
- Database migration errors

### Manual Rollback

**Option 1: GitHub Actions**
1. Find previous successful deployment
2. Re-run that workflow

**Option 2: AWS CLI**
```bash
# Rollback ECS
aws ecs update-service \
  --cluster production-flask-cluster \
  --service production-flask-service \
  --task-definition production-flask-app:PREVIOUS_REVISION

# Rollback Lambda
aws lambda update-alias \
  --function-name production-api-handler \
  --name live \
  --function-version PREVIOUS_VERSION
```

## Cost Optimization

### Development
- Use spot instances for ECS (if available)
- Minimal RDS instance (db.t3.micro)
- Single availability zone

### Production
- Reserved instances for predictable workload
- Auto-scaling for ECS tasks
- Multi-AZ for high availability
- CloudWatch cost monitoring

## Security

### Secrets Management
- GitHub Secrets for CI/CD
- AWS Secrets Manager for runtime
- Environment variables for configuration

### Network Security
- Private subnets for database/cache
- Security groups restrict access
- HTTPS/TLS for all public endpoints

### Access Control
- IAM roles with least privilege
- No hardcoded credentials
- Audit logging enabled

## Disaster Recovery

### Backups
- **RDS:** Automated daily snapshots (7-day retention)
- **S3:** Versioning enabled
- **Configuration:** Stored in Git

### Recovery
```bash
# Restore RDS from snapshot
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier restored-db \
  --db-snapshot-identifier snapshot-id

# Restore S3 data
aws s3 sync s3://backup-bucket s3://production-bucket
```

## Best Practices

### Before Deployment
1. Run tests locally
2. Review changes
3. Check CI results
4. Plan deployment time

### During Deployment
1. Monitor logs
2. Watch health checks
3. Have rollback ready
4. Team on standby

### After Deployment
1. Verify functionality
2. Monitor metrics
3. Check error rates
4. Document changes

## Quick Reference

### Deploy Everything
```
GitHub → Actions → Complete AWS Deployment → Run
```

### Deploy Application
```
GitHub → Actions → Deploy Application → Run
```

### View Logs
```bash
aws logs tail /ecs/production --follow
```

### Rollback
```
GitHub → Actions → Re-run previous successful deployment
```

## Documentation

- **[GITHUB_ACTIONS.md](docs/GITHUB_ACTIONS.md)** - Detailed workflow guide
- **[WORKFLOWS_SUMMARY.md](docs/WORKFLOWS_SUMMARY.md)** - Quick workflow reference
- **[DEPLOYMENT.md](docs/DEPLOYMENT.md)** - Manual deployment guide
- **[README.md](README.md)** - Project overview

## Support

For deployment issues:
1. Check GitHub Actions logs
2. Review CloudWatch logs
3. Check AWS service health
4. Contact DevOps team

