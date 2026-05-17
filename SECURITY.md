# Security policy

## Supported versions
Only the latest commit on `main` is supported.

## Reporting a vulnerability
Please email **maneesh.s99@gmail.com** with details. Do **not** open a public
GitHub issue for security-sensitive reports. We aim to respond within 72 hours.

## DevSecOps controls in this repository

| Control                    | Tool                          | Stage              |
|----------------------------|-------------------------------|--------------------|
| Secret scanning            | Gitleaks (pre-commit + CI)    | Pre-commit, PR, CI |
| SAST (Python)              | Bandit + CodeQL               | CI (every PR)      |
| SAST (JavaScript)          | CodeQL                        | CI (every PR)      |
| SCA (Python)               | pip-audit                     | CI + weekly        |
| SCA (Node)                 | npm audit                     | CI + weekly        |
| Dependency updates         | Dependabot                    | Weekly PRs         |
| IaC scanning               | Checkov + tfsec               | CI (every PR)      |
| Linting                    | Ruff, ESLint                  | CI + pre-commit    |
| Test coverage (≥ 80%)      | pytest-cov                    | CI                 |
| Reproducible builds        | Pinned versions + sha256 hash | Deploy             |
| Least-privilege IAM        | OIDC trust policy (no keys)   | AWS                |
| TLS 1.2+ enforced          | CloudFront + ACM              | Runtime            |
| Security response headers  | CloudFront + FastAPI middleware | Runtime          |
| S3 public access blocked   | Terraform                     | Runtime            |
| Encrypted state            | S3 + DynamoDB locking         | Terraform          |
| CloudWatch logging         | Lambda + API Gateway          | Runtime            |
| X-Ray tracing              | Lambda Active tracing         | Runtime            |
| Rate limiting              | API Gateway throttling        | Runtime            |
| Audit trail                | CloudTrail (account-level)    | Runtime            |

## Branch protection
- `main` requires PR review (CODEOWNERS) and all CI checks to pass.
- Force pushes and direct pushes are disabled.
- Signed commits encouraged.
