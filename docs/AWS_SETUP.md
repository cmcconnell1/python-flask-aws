# AWS OIDC Setup for GitHub Actions

This guide explains how to configure AWS OIDC authentication for GitHub Actions, eliminating the need to store long-lived AWS credentials in GitHub Secrets.

## Overview

This project uses AWS IAM OIDC (OpenID Connect) provider to allow GitHub Actions to authenticate directly to AWS without storing credentials. Additionally, sensitive data like database passwords are stored in AWS Secrets Manager instead of GitHub Secrets.

## Security Benefits

- **No Long-Lived Credentials**: No AWS access keys stored in GitHub
- **Automatic Expiration**: Temporary credentials expire after ~1 hour
- **Fine-Grained Access**: Each environment has its own IAM role with specific permissions
- **Audit Trail**: CloudTrail shows which GitHub workflow assumed which role
- **Secret Centralization**: All sensitive data in AWS Secrets Manager

## Prerequisites

1. AWS Account with administrative access
2. GitHub repository
3. Terraform installed locally (for initial setup)

## One-Time AWS Setup

### Step 1: Bootstrap Terraform State

Before deploying the infrastructure, create the S3 bucket for Terraform state:

```bash
# Replace with your desired bucket name
export TF_STATE_BUCKET="your-terraform-state-bucket"
export AWS_REGION="us-east-1"

# Create S3 bucket for Terraform state
aws s3 mb s3://$TF_STATE_BUCKET --region $AWS_REGION

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket $TF_STATE_BUCKET \
  --versioning-configuration Status=Enabled

# Enable encryption
aws s3api put-bucket-encryption \
  --bucket $TF_STATE_BUCKET \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'

# Block public access
aws s3api put-public-access-block \
  --bucket $TF_STATE_BUCKET \
  --public-access-block-configuration \
    BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

### Step 2: Create Initial Secrets in AWS Secrets Manager

Create secrets for the development environment (before Terraform manages them):

```bash
# Generate secure passwords
DB_PASSWORD=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
JWT_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")

# Create database credentials secret
aws secretsmanager create-secret \
  --name development/database/credentials \
  --description "Database credentials for development environment" \
  --secret-string "{
    \"username\": \"flask_user\",
    \"password\": \"$DB_PASSWORD\",
    \"engine\": \"postgres\",
    \"host\": \"localhost\",
    \"port\": 5432,
    \"dbname\": \"flask_aws_db\"
  }" \
  --region $AWS_REGION

# Create application secrets
aws secretsmanager create-secret \
  --name development/app/secrets \
  --description "Application secrets for development environment" \
  --secret-string "{
    \"secret_key\": \"$SECRET_KEY\",
    \"jwt_secret_key\": \"$JWT_SECRET_KEY\"
  }" \
  --region $AWS_REGION
```

Repeat for staging and production environments:

```bash
# For staging
aws secretsmanager create-secret --name staging/database/credentials --secret-string "{ ... }"
aws secretsmanager create-secret --name staging/app/secrets --secret-string "{ ... }"

# For production
aws secretsmanager create-secret --name production/database/credentials --secret-string "{ ... }"
aws secretsmanager create-secret --name production/app/secrets --secret-string "{ ... }"
```

### Step 3: Deploy Infrastructure with Terraform

Update `terraform/main.tf` backend configuration with your bucket name:

```hcl
terraform {
  backend "s3" {
    bucket = "your-terraform-state-bucket"  # Replace with your bucket
    key    = "flask-app/terraform.tfstate"
    region = "us-east-1"
  }
}
```

Deploy the infrastructure (this creates the OIDC provider and IAM roles):

```bash
cd terraform

# Initialize Terraform
terraform init

# Plan the deployment
terraform plan \
  -var="environment=development" \
  -var="db_username=flask_user" \
  -var="db_password=$DB_PASSWORD" \
  -var="s3_bucket_name=your-app-bucket" \
  -var="secret_key=$SECRET_KEY" \
  -var="jwt_secret_key=$JWT_SECRET_KEY" \
  -var="github_org=your-github-username" \
  -var="github_repo=python-flask-aws" \
  -var="terraform_state_bucket=$TF_STATE_BUCKET" \
  -out=tfplan

# Apply the plan
terraform apply tfplan

# Save the IAM role ARNs (you'll need these for GitHub)
terraform output -json | jq '{
  development: .github_actions_role_development.value,
  staging: .github_actions_role_staging.value,
  production: .github_actions_role_production.value
}'
```

## GitHub Configuration

### Step 1: Configure Repository Variables (Non-Sensitive)

Go to your GitHub repository: **Settings → Secrets and variables → Actions → Variables**

Create these **Variables** (NOT secrets):

```
TF_STATE_BUCKET                = your-terraform-state-bucket
S3_BUCKET_NAME                 = your-app-bucket
AWS_REGION                     = us-east-1
AWS_ACCOUNT_ID                 = 123456789012
AWS_ROLE_ARN_DEVELOPMENT       = arn:aws:iam::123456789012:role/GitHubActionsDeployRole-Development
AWS_ROLE_ARN_STAGING           = arn:aws:iam::123456789012:role/GitHubActionsDeployRole-Staging
AWS_ROLE_ARN_PRODUCTION        = arn:aws:iam::123456789012:role/GitHubActionsDeployRole-Production
```

### Step 2: Configure Repository Secrets (External Services Only)

Go to your GitHub repository: **Settings → Secrets and variables → Actions → Secrets**

Create these **Secrets** (only for external services):

```
SLACK_WEBHOOK_URL              = https://hooks.slack.com/services/YOUR/WEBHOOK/URL (optional)
```

That's it! No AWS credentials in GitHub!

## How It Works

### OIDC Authentication Flow

1. **Workflow Starts**: GitHub Actions workflow runs
2. **Request Token**: GitHub generates an OIDC token for the workflow
3. **Assume Role**: Workflow uses token to assume AWS IAM role
4. **Temporary Credentials**: AWS STS provides temporary credentials (~1 hour)
5. **Deploy**: Workflow uses temporary credentials to deploy

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant OIDC as GitHub OIDC Provider
    participant AWS as AWS IAM
    participant SM as AWS Secrets Manager

    GH->>OIDC: Request OIDC token
    OIDC->>GH: Return signed token
    GH->>AWS: AssumeRoleWithWebIdentity(token)
    AWS->>AWS: Validate token
    AWS->>GH: Return temporary credentials
    GH->>SM: GetSecretValue (with temp creds)
    SM->>GH: Return secrets
    GH->>AWS: Deploy infrastructure/app
```

### Secrets Retrieval Flow

1. **Authenticate**: Workflow assumes IAM role via OIDC
2. **Retrieve**: Use AWS CLI to get secrets from Secrets Manager
3. **Use**: Secrets available as environment variables in workflow
4. **Expire**: Secrets only exist in workflow memory, never stored

## Workflow Example

Here's how workflows now authenticate:

```yaml
jobs:
  deploy:
    runs-on: ubuntu-latest
    permissions:
      id-token: write  # Required for OIDC
      contents: read

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Configure AWS credentials via OIDC
        uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ vars.AWS_ROLE_ARN_PRODUCTION }}
          aws-region: us-east-1
          role-session-name: GitHubActions-${{ github.run_id }}

      - name: Retrieve secrets from AWS
        run: |
          DB_CREDS=$(aws secretsmanager get-secret-value \
            --secret-id production/database/credentials \
            --query SecretString --output text)

          echo "DB_PASSWORD=$(echo $DB_CREDS | jq -r .password)" >> $GITHUB_ENV
```

## IAM Roles and Permissions

### Development Role
- **Trust Policy**: Allows any branch from your repository
- **Permissions**: Full deployment access (non-destructive)
- **Use Case**: Feature branches, development deployments

### Staging Role
- **Trust Policy**: Only `staging` branch
- **Permissions**: Full deployment access
- **Use Case**: Pre-production testing

### Production Role
- **Trust Policy**: Only `main` branch
- **Permissions**: Full deployment access with CloudTrail auditing
- **Use Case**: Production deployments

## Secret Rotation

### Rotating Database Passwords

```bash
# Generate new password
NEW_PASSWORD=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")

# Update secret in Secrets Manager
aws secretsmanager update-secret \
  --secret-id production/database/credentials \
  --secret-string "{
    \"username\": \"flask_user\",
    \"password\": \"$NEW_PASSWORD\",
    \"engine\": \"postgres\",
    \"host\": \"production-db.region.rds.amazonaws.com\",
    \"port\": 5432,
    \"dbname\": \"flask_aws_db\"
  }"

# Update RDS password
aws rds modify-db-instance \
  --db-instance-identifier production-postgres-db \
  --master-user-password "$NEW_PASSWORD" \
  --apply-immediately
```

### Rotating Application Secrets

```bash
# Generate new secrets
NEW_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
NEW_JWT_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")

# Update in Secrets Manager
aws secretsmanager update-secret \
  --secret-id production/app/secrets \
  --secret-string "{
    \"secret_key\": \"$NEW_SECRET_KEY\",
    \"jwt_secret_key\": \"$NEW_JWT_KEY\"
  }"

# Restart ECS service to pick up new secrets
aws ecs update-service \
  --cluster production-flask-cluster \
  --service production-flask-service \
  --force-new-deployment
```

## Troubleshooting

### Error: "Not authorized to perform sts:AssumeRoleWithWebIdentity"

**Cause**: Trust policy mismatch or incorrect role ARN

**Solution**:
1. Verify role ARN in GitHub variables matches IAM role ARN
2. Check IAM role trust policy includes correct repository
3. Ensure branch name matches trust policy condition

```bash
# Check trust policy
aws iam get-role --role-name GitHubActionsDeployRole-Production \
  --query 'Role.AssumeRolePolicyDocument'
```

### Error: "Secret not found"

**Cause**: Secret doesn't exist or wrong environment name

**Solution**:
```bash
# List all secrets
aws secretsmanager list-secrets

# Check secret value (be careful with sensitive data)
aws secretsmanager get-secret-value \
  --secret-id development/database/credentials
```

### Error: "Access denied to secrets"

**Cause**: IAM role lacks Secrets Manager permissions

**Solution**:
```bash
# Check role policies
aws iam list-attached-role-policies \
  --role-name GitHubActionsDeployRole-Development

# Verify Secrets Manager policy is attached
aws iam get-policy-version \
  --policy-arn arn:aws:iam::123456789012:policy/development-github-actions-secrets-access \
  --version-id v1
```

## Security Best Practices

1. **Least Privilege**: Each role has only necessary permissions
2. **Environment Isolation**: Separate roles per environment
3. **Branch Protection**: Production role only works from `main` branch
4. **Audit Logging**: CloudTrail logs all AWS API calls
5. **Secret Rotation**: Rotate secrets regularly (90 days recommended)
6. **Monitoring**: Set up CloudWatch alarms for unusual activity
7. **Review Access**: Regularly audit IAM role permissions

## Cost Optimization

### Secrets Manager Costs
- $0.40 per secret per month
- $0.05 per 10,000 API calls
- **This project**: ~6 secrets × $0.40 = **$2.40/month** (all environments)

### No Additional OIDC Costs
- OIDC authentication is **free**
- No charges for assuming IAM roles
- No charges for STS temporary credentials

### Total Security Cost
- **Before**: Risk of credential leakage
- **After**: $2.40/month + enhanced security

## Migration from Access Keys

If you're migrating from access keys to OIDC:

1. **Deploy OIDC infrastructure** (Terraform)
2. **Test in development** first
3. **Update workflows** one at a time
4. **Verify each works** before next
5. **Delete access keys** from GitHub Secrets
6. **Rotate/delete AWS access keys** in IAM

Do NOT delete access keys until you've verified OIDC works!

## Additional Resources

- [AWS OIDC Documentation](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html)
- [GitHub OIDC Documentation](https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services)
- [AWS Secrets Manager](https://docs.aws.amazon.com/secretsmanager/)
- [Terraform aws_iam_openid_connect_provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/iam_openid_connect_provider)

## Support

For issues with this setup:
1. Check workflow logs in GitHub Actions
2. Check CloudTrail logs in AWS Console
3. Review IAM role trust policies
4. Verify Secrets Manager permissions
5. Consult this documentation

---

**Last Updated**: 2024
**Security Model**: OIDC + Secrets Manager
**Credential Storage**: Zero AWS credentials in GitHub
