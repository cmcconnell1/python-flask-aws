# GitHub Actions Workflows Summary

Quick reference guide for all GitHub Actions workflows.

## Workflow Files

| Workflow | File | Purpose |
|----------|------|---------|
| CI Pipeline | `ci.yml` | Run tests, linting, security scans on PR/push |
| Deploy Infrastructure | `deploy-infrastructure.yml` | Deploy AWS infrastructure with Terraform |
| Deploy Application | `deploy-application.yml` | Deploy Flask app to ECS |
| Deploy Lambda | `deploy-lambda.yml` | Deploy Lambda functions |
| Complete Deployment | `deploy-complete.yml` | Orchestrate full deployment |
| Destroy Infrastructure | `destroy-infrastructure.yml` | Safely destroy environments |
| Terraform Lint | `terraform-lint.yml` | Validate Terraform on PR |

## Quick Actions

### From GitHub Web UI

**Deploy Everything:**
```
Actions → Complete AWS Deployment → Run workflow
- Environment: production
- Components: all
- Auto-approve: true
```

**Deploy Application Only:**
```
Actions → Deploy Application → Run workflow
- Environment: production
```

**Deploy Infrastructure Only:**
```
Actions → Deploy Infrastructure → Run workflow
- Environment: production
- Action: apply
- Auto-approve: true
```

### From Git Commands

**Deploy to Development:**
```bash
git checkout develop
git push origin develop
# Automatically triggers deployment
```

**Deploy to Production:**
```bash
git checkout main
git merge develop
git push origin main
# Automatically triggers deployment
```

**Create Release:**
```bash
git tag -a v1.0.0 -m "Release 1.0.0"
git push origin v1.0.0
```

## Workflow Triggers

### Automatic Triggers

| Event | Workflow | Environment |
|-------|----------|-------------|
| Push to `main` | Infrastructure | Production |
| Push to `main` | Application | Production |
| Push to `develop` | Infrastructure | Development |
| Push to `develop` | Application | Development |
| PR to `main`/`develop` | CI Pipeline | All |
| Lambda code change | Deploy Lambda | Auto-detected |

### Manual Triggers

All deployment workflows support manual triggering from GitHub Actions UI with customizable parameters.

## Environment Flow

```
Development (develop branch)
    ↓
    ↓ (Manual approval)
    ↓
Staging (staging branch)
    ↓
    ↓ (Manual approval)
    ↓
Production (main branch)
```

## Deployment Components

### Infrastructure (Terraform)
- VPC with subnets and NAT gateways
- RDS PostgreSQL database
- ElastiCache Redis cluster
- S3 buckets
- ECS Fargate cluster
- Lambda functions
- API Gateway
- CloudWatch monitoring

### Application (ECS)
- Docker image build
- ECR push
- ECS service update
- Database migrations
- Health checks
- Rollback on failure

### Lambda Functions
- api_handler - API Gateway integration
- image_processor - S3 event processing
- scheduled_task - CloudWatch Events cron

## Monitoring

### During Deployment

**GitHub Actions:**
- Real-time logs in Actions tab
- Step-by-step execution
- Failure notifications

**Slack Notifications:**
- Deployment started
- Deployment succeeded
- Deployment failed
- Rollback initiated

### After Deployment

**CloudWatch:**
```bash
# Application logs
aws logs tail /ecs/production --follow

# Lambda logs
aws logs tail /aws/lambda/production-api-handler --follow

# Service metrics
Open CloudWatch dashboard in AWS Console
```

**Health Checks:**
```bash
# API health
curl https://your-alb-url/api/v1/health

# Detailed health
curl https://your-alb-url/api/v1/health/detailed
```

## Rollback

### Automatic Rollback

Production deployments automatically rollback on:
- Health check failures
- Service instability
- Database migration errors

### Manual Rollback

**Option 1: Re-run previous deployment**
1. Go to Actions tab
2. Find last successful deployment
3. Click "Re-run all jobs"

**Option 2: Deploy previous image**
```bash
aws ecs update-service \
  --cluster production-flask-cluster \
  --service production-flask-service \
  --task-definition production-flask-app:PREVIOUS_REVISION
```

## Safety Features

### Pre-deployment Checks
- Terraform plan validation
- Security scanning
- Linting and formatting
- Automated tests

### Production Safeguards
- Manual approval option
- Confirmation requirements
- Backup creation
- Gradual rollout capability
- Automatic rollback

### Destruction Protection
- Production destroy blocked
- Manual confirmation required ("DESTROY")
- Automatic backups before destruction
- Audit trail

## Secrets Required

Set these in GitHub repository settings:

```
Required:
- AWS_ACCESS_KEY_ID
- AWS_SECRET_ACCESS_KEY
- TF_STATE_BUCKET
- DB_USERNAME
- DB_PASSWORD
- S3_BUCKET_NAME

Optional:
- SLACK_WEBHOOK_URL
- PRIVATE_SUBNET_IDS
- APP_SECURITY_GROUP_ID
```

## Common Workflows

### New Feature Deployment

```bash
# 1. Develop feature
git checkout -b feature/new-feature
# ... make changes ...
git commit -am "Add new feature"

# 2. Create PR
git push origin feature/new-feature
# Create PR in GitHub → CI runs automatically

# 3. Merge to develop
# After PR approval, merge to develop
# → Auto-deploys to development

# 4. Test in development
# Verify feature works

# 5. Promote to production
git checkout main
git merge develop
git push origin main
# → Auto-deploys to production
```

### Hotfix Deployment

```bash
# 1. Create hotfix branch
git checkout -b hotfix/critical-bug

# 2. Fix and test
git commit -am "Fix critical bug"
git push origin hotfix/critical-bug

# 3. Deploy immediately
# Use GitHub Actions to deploy to production
# Actions → Deploy Application → Run workflow
```

### Infrastructure Update

```bash
# 1. Update Terraform files
cd terraform/
# ... make changes ...

# 2. Test plan
git commit -am "Update infrastructure"
git push origin develop

# 3. Review plan in GitHub Actions

# 4. Apply to production
git checkout main
git merge develop
git push origin main
```

## Troubleshooting

### Workflow Won't Start

**Check:**
- Branch name correct?
- Workflow file syntax valid?
- Secrets configured?
- GitHub Actions enabled?

### Deployment Fails

**Steps:**
1. Check workflow logs
2. Review CloudWatch logs
3. Verify AWS resources
4. Check security groups
5. Validate configuration

### Rollback Not Working

**Try:**
1. Manual rollback via AWS CLI
2. Check ECS task definitions
3. Verify previous versions exist
4. Review rollback logs

## Best Practices

1. **Always test in development first**
2. **Review CI results before merging**
3. **Monitor deployments actively**
4. **Keep rollback plan ready**
5. **Document all changes**
6. **Use feature flags for big changes**
7. **Deploy during low-traffic periods**
8. **Have team on standby for prod deploys**

## Related Documentation

- [GITHUB_ACTIONS.md](GITHUB_ACTIONS.md) - Detailed workflow guide
- [DEPLOYMENT.md](DEPLOYMENT.md) - Manual deployment guide
- [README.md](../README.md) - Project overview
- [API.md](API.md) - API documentation

---

For questions or issues with workflows:
1. Check workflow logs
2. Review this documentation
3. Contact DevOps team
4. Open GitHub issue
