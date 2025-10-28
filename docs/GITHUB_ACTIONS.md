# GitHub Actions Deployment Guide

Complete guide to deploying the Flask AWS Backend using GitHub Actions workflows.

## Overview

This project includes comprehensive GitHub Actions workflows for complete AWS deployment lifecycle management:

- **Infrastructure Deployment** - Deploy AWS resources with Terraform
- **Application Deployment** - Deploy containerized Flask app to ECS
- **Lambda Deployment** - Deploy serverless functions
- **Complete Deployment** - Deploy all components together
- **Infrastructure Destruction** - Safely destroy environments

## Prerequisites

### Required GitHub Secrets

Configure these secrets in your GitHub repository (Settings → Secrets and variables → Actions):

```
AWS_ACCESS_KEY_ID         - AWS access key with deployment permissions
AWS_SECRET_ACCESS_KEY     - AWS secret access key
TF_STATE_BUCKET          - S3 bucket name for Terraform state
DB_USERNAME              - PostgreSQL database username
DB_PASSWORD              - PostgreSQL database password
S3_BUCKET_NAME           - S3 bucket name for application storage
SLACK_WEBHOOK_URL        - (Optional) Slack webhook for notifications
PRIVATE_SUBNET_IDS       - Comma-separated private subnet IDs
APP_SECURITY_GROUP_ID    - Security group ID for application
```

### Required AWS Permissions

The AWS credentials need permissions for:
- EC2 (VPC, Subnets, Security Groups, ALB)
- RDS (PostgreSQL instances, snapshots)
- ElastiCache (Redis clusters)
- S3 (Buckets and objects)
- ECS (Clusters, services, tasks)
- ECR (Image registry)
- Lambda (Functions, layers, versions)
- IAM (Roles and policies)
- CloudWatch (Logs, metrics, alarms)
- Terraform state management

## Deployment Workflows

### 1. Deploy Infrastructure

**File:** `.github/workflows/deploy-infrastructure.yml`

**Purpose:** Deploy or update AWS infrastructure using Terraform

**Triggers:**
- **Manual:** GitHub UI (Actions → Deploy Infrastructure → Run workflow)
- **Automatic:** Push to `main` or `develop` with Terraform changes
- **Pull Request:** Plan only on PR with Terraform changes

**Manual Deployment:**

1. Go to **Actions** tab
2. Select **Deploy Infrastructure**
3. Click **Run workflow**
4. Choose options:
   - **Environment:** development / staging / production
   - **Action:** plan / apply / destroy
   - **Auto-approve:** Enable to skip manual confirmation
5. Click **Run workflow**

**From Git:**

```bash
# Deploy to development (automatic on push)
git push origin develop

# Deploy to production (automatic on push)
git push origin main

# Create infrastructure with tag
git tag -a infra-v1.0.0 -m "Deploy infrastructure"
git push origin infra-v1.0.0
```

**What it does:**
- Validates Terraform configuration
- Creates execution plan
- Applies infrastructure changes
- Stores Terraform state in S3
- Creates VPC, RDS, ElastiCache, S3, ECS, Lambda, etc.

### 2. Deploy Application

**File:** `.github/workflows/deploy-application.yml`

**Purpose:** Build and deploy containerized Flask application to ECS

**Triggers:**
- **Manual:** GitHub UI
- **Automatic:** Push to `main` or `develop` with application code changes
- **Workflow:** After successful infrastructure deployment

**Manual Deployment:**

1. Go to **Actions** tab
2. Select **Deploy Application**
3. Click **Run workflow**
4. Choose:
   - **Environment:** development / staging / production
   - **Force deploy:** Skip change detection
5. Click **Run workflow**

**What it does:**
- Builds Docker image
- Scans for vulnerabilities
- Pushes to ECR
- Updates ECS task definition
- Deploys to ECS cluster
- Runs database migrations
- Verifies deployment health

### 3. Deploy Lambda Functions

**File:** `.github/workflows/deploy-lambda.yml`

**Purpose:** Deploy AWS Lambda functions

**Triggers:**
- **Manual:** GitHub UI
- **Automatic:** Push with Lambda code changes

**Manual Deployment:**

1. Go to **Actions** tab
2. Select **Deploy Lambda Functions**
3. Click **Run workflow**
4. Choose:
   - **Environment:** development / staging / production
   - **Functions:** all / api_handler / image_processor / scheduled_task
5. Click **Run workflow**

**Deploy specific functions:**
```
Functions: api_handler,image_processor
```

**What it does:**
- Packages Lambda functions with dependencies
- Deploys to AWS Lambda
- Updates function configuration
- Creates function versions and aliases
- Tests function invocation

### 4. Complete Deployment

**File:** `.github/workflows/deploy-complete.yml`

**Purpose:** Deploy all components together with orchestration

**Triggers:**
- **Manual only:** GitHub UI

**Manual Deployment:**

1. Go to **Actions** tab
2. Select **Complete AWS Deployment**
3. Click **Run workflow**
4. Configure:
   - **Environment:** development / staging / production
   - **Components:** all / infrastructure-only / application-only / lambda-only
   - **Terraform action:** plan / apply / destroy
   - **Auto-approve:** Skip confirmations
5. Click **Run workflow**

**What it does:**
- Validates deployment plan
- Deploys infrastructure (if selected)
- Deploys application (if selected)
- Deploys Lambda functions (if selected)
- Runs smoke tests
- Generates deployment report
- Creates deployment tags
- Handles rollback on failure

**Deployment Scenarios:**

**Full deployment:**
```
Components: all
Terraform action: apply
Auto-approve: true
```

**Infrastructure only:**
```
Components: infrastructure-only
Terraform action: apply
```

**Application only:**
```
Components: application-only
```

### 5. Destroy Infrastructure

**File:** `.github/workflows/destroy-infrastructure.yml`

**Purpose:** Safely destroy environment infrastructure

**Triggers:**
- **Manual only:** GitHub UI (with safety checks)

**CAUTION:** This permanently destroys infrastructure!

**Manual Destruction:**

1. Go to **Actions** tab
2. Select **Destroy Infrastructure**
3. Click **Run workflow**
4. Configure:
   - **Environment:** development / staging (production blocked)
   - **Confirm destroy:** Type "DESTROY" exactly
   - **Backup data:** Create backups before destroying
5. Click **Run workflow**

**What it does:**
- Validates destruction request
- Creates RDS snapshots
- Backs up S3 data
- Exports configuration
- Stops ECS services
- Deletes ECR images
- Destroys Terraform resources
- Sends notifications

**Safety Features:**
- Production environment blocked
- Manual confirmation required
- Automatic backups
- Audit trail
- Slack notifications

## Automated Deployments

### Branch-based Deployments

**Development Environment:**
```bash
# Automatic deployment to development
git checkout develop
git commit -am "Update feature"
git push origin develop
```

**Production Environment:**
```bash
# Automatic deployment to production
git checkout main
git merge develop
git push origin main
```

### Tag-based Deployments

```bash
# Create release tag
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0

# Infrastructure version
git tag -a infra-v1.0.0 -m "Infrastructure update"
git push origin infra-v1.0.0
```

## Workflow Features

### Conditional Logic

Workflows include smart conditional logic:

- **Environment detection:** Auto-selects environment based on branch
- **Change detection:** Only deploys when relevant files change
- **Dependency management:** Waits for infrastructure before deploying app
- **Failure handling:** Automatic rollback on production failures

### Notifications

All workflows support Slack notifications (if configured):

- Deployment started
- Deployment successful
- Deployment failed
- Rollback initiated

### Artifacts

Workflows generate artifacts:

- **Terraform outputs:** Infrastructure details
- **Deployment reports:** Summary of changes
- **Backup manifests:** Destruction backups

Access artifacts in the workflow run page.

## Deployment Strategies

### Development

**Strategy:** Continuous Deployment
```bash
git push origin develop
# Automatically deploys to development
```

**Features:**
- Fast iteration
- Automatic testing
- No manual approval

### Staging

**Strategy:** Manual Approval
```
1. Push to staging branch
2. Review in GitHub Actions
3. Manually approve deployment
```

**Features:**
- QA testing
- Manual verification
- Pre-production validation

### Production

**Strategy:** Controlled Release
```
1. Merge to main
2. Create release tag
3. Auto-deploy with rollback capability
```

**Features:**
- Blue-green deployment
- Health checks
- Automatic rollback
- Smoke tests

## Monitoring Deployments

### GitHub Actions UI

1. Go to **Actions** tab
2. View running/completed workflows
3. Click workflow run for details
4. Review logs for each step

### CloudWatch

After deployment, monitor in AWS:

```bash
# View ECS logs
aws logs tail /ecs/production --follow

# View Lambda logs
aws logs tail /aws/lambda/production-api-handler --follow

# Check service health
aws ecs describe-services \
  --cluster production-flask-cluster \
  --services production-flask-service
```

### Health Checks

The workflows perform automatic health checks:

- API endpoint availability
- Database connectivity
- Cache responsiveness
- Service stability

## Rollback Procedures

### Automatic Rollback

Production deployments automatically rollback on failure:

```
Deployment fails → Previous version restored → Team notified
```

### Manual Rollback

**Via GitHub Actions:**

1. Find previous successful deployment
2. Re-run that workflow
3. Or use previous image tag

**Via AWS CLI:**

```bash
# List previous task definitions
aws ecs list-task-definitions \
  --family-prefix production-flask-app \
  --sort DESC

# Update service with previous version
aws ecs update-service \
  --cluster production-flask-cluster \
  --service production-flask-service \
  --task-definition production-flask-app:PREVIOUS_REVISION \
  --force-new-deployment
```

## Troubleshooting

### Workflow Fails at Terraform

**Problem:** Terraform plan/apply fails

**Solutions:**
```bash
# Check AWS credentials
# Verify secrets are set correctly
# Review Terraform state lock
# Check AWS service limits
```

### Docker Build Fails

**Problem:** Image build or push fails

**Solutions:**
```bash
# Check Dockerfile syntax
# Verify ECR repository exists
# Review build logs
# Check disk space
```

### ECS Deployment Fails

**Problem:** Service won't stabilize

**Solutions:**
```bash
# Check task definition
# Review container logs
# Verify security groups
# Check ALB target groups
```

### Lambda Deployment Fails

**Problem:** Function won't update

**Solutions:**
```bash
# Check package size (<50MB)
# Verify function exists
# Review IAM permissions
# Check CloudWatch logs
```

## Best Practices

### Development

1. Always test in development first
2. Use feature branches
3. Run CI checks before merging
4. Review deployment logs

### Staging

1. Mirror production configuration
2. Run full integration tests
3. Perform load testing
4. Verify monitoring

### Production

1. Deploy during low-traffic periods
2. Monitor CloudWatch dashboards
3. Keep rollback plan ready
4. Document changes
5. Notify team before deployment

### Security

1. Rotate AWS credentials regularly
2. Use least-privilege IAM policies
3. Enable CloudTrail logging
4. Review security group rules
5. Scan images for vulnerabilities

## Advanced Usage

### Custom Environments

Create new environment:

1. Add environment in GitHub Settings
2. Configure environment secrets
3. Update workflow files with new environment
4. Create Terraform workspace

### Multi-Region Deployment

Modify workflows to deploy across regions:

```yaml
strategy:
  matrix:
    region: [us-east-1, eu-west-1, ap-southeast-1]
```

### Canary Deployments

Implement gradual rollout:

```yaml
- Deploy to 10% of instances
- Monitor for 15 minutes
- Deploy to 50% of instances
- Monitor for 15 minutes
- Deploy to 100% of instances
```

## Support

For deployment issues:

1. Check workflow logs in GitHub Actions
2. Review CloudWatch logs
3. Check AWS service health dashboard
4. Contact DevOps team
5. Review deployment reports

---

**Last Updated:** [Current Date]
**Maintained by:** DevOps Team
