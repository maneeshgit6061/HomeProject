# Flight Reservation on AWS Lambda

A serverless flight-reservation web app that lives at
**`https://maneeshonline.com/reservation`**. The frontend is a React + Vite
SPA served from S3 through CloudFront, and the backend is a FastAPI
application running on AWS Lambda behind API Gateway. Everything is
provisioned with Terraform and shipped through GitHub Actions with a full
DevSecOps gate set.

```
                    ┌──────────────────────────────┐
                    │   maneeshonline.com (Route53)│
                    └────────────────┬─────────────┘
                                     │ TLS (ACM cert, us-east-1)
                          ┌──────────▼──────────┐
                          │     CloudFront      │
                          │  (CDN + WAF-ready)  │
                          └─────┬──────────┬────┘
        /reservation/*          │          │  /reservation/api/*
        (CF function strips     │          │  (no cache, forwards
         prefix, SPA fallback)  ▼          ▼   all headers)
                   ┌────────────────┐  ┌──────────────────┐
                   │   S3 bucket    │  │  API Gateway     │
                   │  (private,     │  │  (HTTP API v2)   │
                   │   OAC only)    │  └─────────┬────────┘
                   └────────────────┘            │ AWS_PROXY
                                                 ▼
                                       ┌──────────────────┐
                                       │  Lambda (arm64)  │
                                       │  Python 3.12     │
                                       │  FastAPI+Mangum  │
                                       └─────────┬────────┘
                                                 ▼
                                          CloudWatch Logs
                                          X-Ray traces
```

## Repository layout

```
backend/        FastAPI Lambda app, tests, dependencies
frontend/       React + Vite SPA (built for /reservation/ base path)
infra/          Terraform: S3, CloudFront, ACM, Lambda, API Gateway, Route 53
.github/
  workflows/    ci.yml, deploy.yml
  dependabot.yml, CODEOWNERS, PR template
docs/           Architecture diagram, AWS setup steps
SECURITY.md     DevSecOps control matrix
```

## Quick start (local)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
uvicorn app.main:app --reload --port 8000

# Frontend (in a separate terminal)
cd frontend
npm install
npm run dev   # → http://localhost:5173/reservation/
```

The Vite dev server proxies `/reservation/api/*` to the local FastAPI server.

## Deployment overview

A push to `main` runs CI (tests + 6 security scanners) and, on green, runs
the `Deploy` workflow which:

1. Builds a reproducible `lambda.zip` (Linux/arm64 wheels, deterministic
   timestamps).
2. Builds the React app with `base: '/reservation/'`.
3. Assumes an OIDC role into AWS (no static keys), runs
   `terraform plan` then `apply`.
4. Syncs the built SPA to S3 with cache-busted asset URLs and a
   `no-cache` `index.html`.
5. Issues a CloudFront invalidation for `/reservation/*`.
6. Hits `/reservation/api/health` as a post-deploy smoke test.

Full step-by-step bootstrap, including AWS prerequisites and required GitHub
secrets, is in [`docs/SETUP.md`](docs/SETUP.md).

## DevSecOps gates

| Gate                    | Tool                          | Blocking? |
|-------------------------|-------------------------------|-----------|
| Lint (Python / JS)      | Ruff / ESLint                 | yes       |
| Unit tests + coverage   | pytest (≥80%) / Vitest        | yes       |
| SAST                    | Bandit + CodeQL (python, js)  | yes       |
| SCA                     | pip-audit + npm audit         | yes       |
| Secret scan             | Gitleaks                      | yes       |
| IaC scan                | Checkov + tfsec               | yes       |
| Format check            | terraform fmt -check          | yes       |
| Dependency PRs          | Dependabot (weekly)           | n/a       |
| Pre-commit              | Ruff/Bandit/Gitleaks/TF       | local     |

Findings from Bandit, CodeQL, Checkov, and tfsec all upload SARIF to the
GitHub **Security → Code scanning** tab.

See [`SECURITY.md`](SECURITY.md) for the full control matrix.

## Application

- **API** routes (`/reservation/api/...`):
  - `GET /health`
  - `GET /flights?origin=JFK&destination=LAX`
  - `GET /flights/{id}`
  - `POST /reservations` `{ flight_id, passenger_name, passenger_email, seats }`
  - `GET /reservations`
  - `GET /reservations/{id}`
  - `DELETE /reservations/{id}`
  - OpenAPI: `/reservation/api/docs`
- **UI** features: flight search by IATA code, booking form with seat count
  & price preview, reservation list with cancellation.
- **Storage**: in-memory (per the chosen scope). Trivial to swap for
  DynamoDB — only `backend/app/store.py` would change.

## Costs

In a typical month of light demo use (CloudFront free tier, Lambda free
tier, S3 a few MB, Route 53 zone $0.50): **under $1/month**. Heaviest cost
is the Route 53 hosted zone, which you already own.
