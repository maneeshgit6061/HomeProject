# Setup & deployment guide

This guide walks through everything required to deploy the reservation app
to `https://maneeshonline.com/reservation` from scratch.

## 1. Prerequisites

Local tools (only needed for manual ops; CI does the real work):

- [Terraform](https://developer.hashicorp.com/terraform/install) ≥ 1.6
- [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- Python 3.12, Node.js 20
- `pre-commit` (`pip install pre-commit && pre-commit install`)

AWS prerequisites:

- An AWS account where you have permissions to create CloudFront, Lambda,
  API Gateway, IAM, S3, ACM, Route 53.
- A Route 53 public hosted zone for `maneeshonline.com` (you already have this).

## 2. Bootstrap the Terraform backend

Terraform stores its state in S3, locked with DynamoDB. Run this **once**
per AWS account, in `us-east-1`:

```bash
aws s3api create-bucket \
  --bucket maneeshonline-tfstate \
  --region us-east-1
aws s3api put-bucket-versioning \
  --bucket maneeshonline-tfstate \
  --versioning-configuration Status=Enabled
aws s3api put-bucket-encryption \
  --bucket maneeshonline-tfstate \
  --server-side-encryption-configuration '{
    "Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]
  }'
aws s3api put-public-access-block \
  --bucket maneeshonline-tfstate \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

aws dynamodb create-table \
  --table-name maneeshonline-tflock \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region us-east-1
```

## 3. Create the GitHub OIDC role in AWS

GitHub Actions deploys without long-lived AWS keys by using OIDC federation.
Create the trust + permission policies once:

```bash
# Trust policy — replace OWNER/REPO with your GitHub org/repo
cat > trust.json <<'EOF'
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": { "Federated": "arn:aws:iam::ACCOUNT_ID:oidc-provider/token.actions.githubusercontent.com" },
    "Action": "sts:AssumeRoleWithWebIdentity",
    "Condition": {
      "StringEquals": { "token.actions.githubusercontent.com:aud": "sts.amazonaws.com" },
      "StringLike":   { "token.actions.githubusercontent.com:sub": "repo:OWNER/REPO:*" }
    }
  }]
}
EOF

# If you have never federated GitHub before:
aws iam create-open-id-connect-provider \
  --url https://token.actions.githubusercontent.com \
  --client-id-list sts.amazonaws.com \
  --thumbprint-list 6938fd4d98bab03faadb97b34396831e3780aea1

aws iam create-role --role-name reservation-deploy --assume-role-policy-document file://trust.json

# Attach a managed PowerUser policy (tighten for production):
aws iam attach-role-policy --role-name reservation-deploy \
  --policy-arn arn:aws:iam::aws:policy/PowerUserAccess
aws iam attach-role-policy --role-name reservation-deploy \
  --policy-arn arn:aws:iam::aws:policy/IAMFullAccess
```

> For production-grade least privilege, replace the managed policies with
> a custom policy scoped to the actual resources (S3 bucket, CloudFront
> distribution, Lambda function, etc.).

## 4. Add the GitHub secret

In your GitHub repo settings → **Secrets and variables → Actions**, add:

| Name                  | Value                                                          |
|-----------------------|----------------------------------------------------------------|
| `AWS_DEPLOY_ROLE_ARN` | `arn:aws:iam::ACCOUNT_ID:role/reservation-deploy`              |

No other secrets are needed — the workflows use the role above for AWS
access and `GITHUB_TOKEN` (auto-provided) for SARIF uploads.

## 5. Configure the production environment

In GitHub → **Settings → Environments → New environment**, create one
called `production`. The deploy workflow's `terraform-apply` and
`terraform-plan` jobs both reference this environment, so you can:

- Require manual approval before terraform applies
- Restrict to the `main` branch
- Inject environment-scoped secrets if needed

## 6. Branch protection

Recommended `main` branch protections:

- Require a pull request before merging (1 approval)
- Require status checks: `Backend · lint + unit tests`,
  `Frontend · lint + unit tests + build`, `SAST · CodeQL`,
  `SAST · Bandit (Python)`, `SCA · pip-audit + npm audit`,
  `Secret scan · Gitleaks`, `IaC · Checkov + tfsec`
- Require conversation resolution
- Restrict force pushes

## 7. First deploy

```bash
git init -b main
git remote add origin git@github.com:OWNER/REPO.git
git add .
git commit -m "Initial commit"
git push -u origin main
```

The first run will:

1. Provision the CloudFront distribution, S3 buckets, Lambda, API Gateway
2. Request an ACM cert for `maneeshonline.com` (DNS-validated via the
   Route 53 records Terraform creates)
3. Point the Route 53 `A`/`AAAA` apex record at CloudFront
4. Upload `dist/` to S3 and invalidate the CDN

Initial CloudFront deploys can take **20–40 minutes** for the distribution
to reach `Deployed` state. Subsequent deploys are < 5 minutes.

## 8. Verifying the deploy

```bash
curl https://maneeshonline.com/reservation/api/health
# → {"status":"ok","version":"1.0.0", ...}
open https://maneeshonline.com/reservation/
```

## 9. Tearing down

```bash
cd infra
terraform destroy
# Then manually remove the bootstrap S3 bucket + DynamoDB table if desired
```

## Troubleshooting

- **ACM cert stuck in `PENDING_VALIDATION`** — confirm the Route 53 zone
  is authoritative (NS records at your registrar match the zone).
- **CloudFront returns the S3 XML 403** — invalidate `/index.html`, and
  check that the rewrite CloudFront function is associated with the
  default behavior.
- **Lambda 502** — check `/aws/lambda/reservation-api` logs. The Mangum
  handler path is `app.main.handler`; package layout must include
  `app/main.py` at the zip root.
