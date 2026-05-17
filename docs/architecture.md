# Architecture

## Request flow

A user opens `https://maneeshonline.com/reservation/`:

1. DNS resolves through Route 53 to the CloudFront distribution.
2. CloudFront terminates TLS with the ACM cert in `us-east-1`.
3. A CloudFront Function strips the `/reservation` prefix and rewrites
   prefix-less, extension-less paths to `/index.html` (SPA fallback).
4. CloudFront fetches the asset from the private S3 bucket through OAC
   (Origin Access Control, signed with SigV4).
5. The browser loads `index.html`, then `assets/*.js` and `assets/*.css`.

When the SPA calls the API at `/reservation/api/...`:

1. CloudFront matches the `/reservation/api/*` behavior, disables caching,
   and forwards the request to the API Gateway HTTP API origin over TLS.
2. API Gateway invokes the Lambda function (Python 3.12 on arm64) using
   the v2 payload format.
3. Mangum translates the API Gateway event into an ASGI scope and hands
   it to FastAPI.
4. FastAPI validates the input with Pydantic, calls the in-memory store,
   and returns a JSON response. Security headers are added by middleware.
5. CloudFront returns the response to the browser, layering on the
   managed `Security Headers` policy.

## Why these choices

- **CloudFront + S3 for the SPA**: cheap, fast, no compute idle time.
  Static hosting is the right primitive for a Vite build output.
- **API Gateway HTTP API (v2)** over REST API: ~70% cheaper, lower
  latency, and Mangum supports the v2 payload format natively.
- **Lambda on arm64**: 20% cheaper and faster than x86 for Python.
- **FastAPI + Mangum**: real OpenAPI spec, Pydantic validation, and
  the exact same code can run on a regular server or a container if
  you ever outgrow Lambda.
- **OAC, not OAI**: AWS deprecated OAI for new use cases; OAC supports
  SigV4 and works with KMS-encrypted buckets.

## Security in depth

- TLS 1.2+ enforced at CloudFront (`minimum_protocol_version`).
- HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy via
  the CloudFront managed `SecurityHeadersPolicy` and FastAPI middleware.
- Content-Security-Policy in `index.html` blocks third-party scripts
  by default; tighten further as needed.
- S3 buckets have public access fully blocked; only CloudFront's OAC
  can read them.
- Lambda has no internet egress beyond CloudWatch (no VPC needed; the
  in-memory store has no outbound calls).
- API Gateway has per-route throttling (50 RPS, burst 100).
- All access logs flow to a dedicated S3 log bucket with 90-day lifecycle.
- X-Ray active tracing on Lambda for runtime visibility.

## What changes if you swap the in-memory store for DynamoDB

Only `backend/app/store.py`. Add a `dynamodb` resource in
`infra/lambda.tf`, attach an IAM policy that grants
`PutItem/GetItem/Query/DeleteItem` on that table to the Lambda role,
and set a `TABLE_NAME` env var. The API contract stays identical.
