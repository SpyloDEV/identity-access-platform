# Identity Access Platform

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-15-111111?logo=nextdotjs)](https://nextjs.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-BB0000)](https://www.sqlalchemy.org/)
[![CI](https://github.com/SpyloDEV/identity-access-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/SpyloDEV/identity-access-platform/actions/workflows/ci.yml)

Identity Access Platform is a production-style IAM control plane for SaaS companies. It manages tenants, applications, users, roles, permissions, sessions, API keys, OAuth-style mock flows, security events, audit trails, and access policies from one internal dashboard.

This project is built to look like real security and platform engineering work, not a tutorial CRUD app.

## Why this is lead-level

- Tenant-aware data model with organizations, tenants, applications, memberships, sessions, roles, and scoped API keys.
- JWT access tokens plus refresh-token rotation and session revocation.
- RBAC service layer with default roles, custom roles, permission assignment, and permission checks.
- OAuth authorization-code mock provider with redirect URI validation, client secrets, code exchange, and userinfo.
- Security event and audit log streams for authentication, API key, role, and policy activity.
- Policy engine for production-app guardrails, sensitive role management, revoked keys, and failed-login warnings.
- Fullstack dashboard with enterprise SaaS navigation, KPI cards, tables, charts, and security timelines.
- Docker, Alembic migrations, pytest coverage, Ruff/Black, and GitHub Actions CI.

## Tech stack

| Layer | Stack |
| --- | --- |
| Frontend | Next.js 15, TypeScript, Tailwind CSS, shadcn-style components, TanStack Query, React Hook Form, Zod, Recharts |
| Backend | Python 3.11, FastAPI, Pydantic, SQLAlchemy 2.0 async ORM |
| Data | PostgreSQL, Alembic migrations, Redis |
| Security | JWT access tokens, refresh tokens, password hashing, API key hashing, RBAC policies |
| DevOps | Docker, docker-compose, Makefile, GitHub Actions CI, Ruff, Black, Pytest |

## Architecture overview

```mermaid
flowchart LR
  Browser[Next.js dashboard] --> API[FastAPI API]
  SDK[SDK clients] --> API
  API --> Auth[Auth service]
  API --> RBAC[Role and permission service]
  API --> OAuth[OAuth mock service]
  API --> Policy[Policy engine]
  API --> Audit[Audit and security logs]
  Auth --> Postgres[(PostgreSQL)]
  RBAC --> Postgres
  OAuth --> Postgres
  Policy --> Postgres
  API --> Redis[(Redis)]
```

## Feature overview

- Register, login, logout, current user, password reset mock, and email verification mock.
- Refresh token rotation with database-backed sessions and revoke flows.
- Organizations, tenants, and membership roles: `owner`, `admin`, `developer`, `support`, `viewer`.
- Application registry with environment, redirect URLs, allowed origins, status, client ID, and hashed client secret.
- RBAC roles and permissions such as `users:read`, `roles:manage`, `apps:manage`, `api_keys:manage`, and `security_events:read`.
- API keys with hashed storage, scopes, permissions, last-used tracking, revoke, and rotate.
- OAuth mock endpoints: `/oauth/authorize`, `/oauth/token`, `/oauth/userinfo`.
- Security events for login success/failure, logout, password reset, session revoke, API key changes, role assignment, and suspicious login signals.
- Audit logs for organization, application, role, API key, and policy actions.
- Analytics for users, sessions, failed logins, revoked keys, security events, and top applications.

## API examples

### Register and login

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"owner@identity.local","password":"SecurePass123!","full_name":"Demo Owner"}'

curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"owner@identity.local","password":"SecurePass123!"}'
```

### Create an organization and application

```bash
curl -X POST http://localhost:8000/api/v1/organizations \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Acme Identity"}'

curl -X POST http://localhost:8000/api/v1/applications \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_id":"org_id",
    "name":"Admin Dashboard",
    "environment":"production",
    "redirect_urls":["https://app.example.com/callback"],
    "allowed_origins":["https://app.example.com"]
  }'
```

### OAuth mock flow

```bash
curl "http://localhost:8000/api/v1/oauth/authorize?client_id=app_demo_dashboard&redirect_uri=https://dashboard.example.com/callback&scope=openid%20profile%20email" \
  -H "Authorization: Bearer $ACCESS_TOKEN"

curl -X POST http://localhost:8000/api/v1/oauth/token \
  -H "Content-Type: application/json" \
  -d '{
    "code":"code_from_authorize",
    "client_id":"app_demo_dashboard",
    "client_secret":"appsec_demo_dashboard",
    "redirect_uri":"https://dashboard.example.com/callback"
  }'
```

### Policy evaluation

```json
{
  "organization_id": "org_id",
  "action": "application:create",
  "context": {
    "environment": "production"
  }
}
```

Example response:

```json
{
  "allowed": true,
  "results": [
    {
      "allowed": true,
      "policy": "baseline_access_policy",
      "message": "No blocking identity policies matched this request.",
      "severity": "info"
    }
  ]
}
```

## Dashboard pages

- `/dashboard` identity control center
- `/organizations` tenant and organization overview
- `/applications` OAuth client registry
- `/users` user lifecycle directory
- `/roles` role catalog
- `/permissions` RBAC matrix
- `/sessions` session inventory and revocation state
- `/api-keys` API key management
- `/security-events` security event timeline
- `/audit-logs` administrative audit trail
- `/analytics` identity analytics
- `/settings` security posture settings

## Screenshots

Add screenshots here after running the dashboard locally:

- Identity control center overview
- Application registry and OAuth clients
- RBAC permission matrix
- Security event timeline

## Local setup

```bash
cp .env.example .env
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open:

- API docs: http://localhost:8000/docs
- Frontend: http://localhost:3000

## Docker setup

```bash
cp .env.example .env
docker compose up --build
```

Services:

- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## Tests and quality

```bash
make test
make lint
make migrate
```

CI runs Ruff, Black, Pytest, ESLint, TypeScript typecheck, and Next.js build.

## Demo credentials

The seed script creates demo users with password `DemoPass123!`:

| User | Role |
| --- | --- |
| `owner@identity.local` | owner |
| `admin@identity.local` | admin |
| `developer@identity.local` | developer |
| `viewer@identity.local` | viewer |

Run seed data after migrations:

```bash
cd backend
python scripts/seed_demo.py
```

## Folder structure

```text
backend/
  app/
    api/routes/          FastAPI route modules
    core/                config, security, permissions, logging
    db/                  async SQLAlchemy session and base models
    models/              ORM models for IAM domain
    schemas/             Pydantic request/response models
    repositories/        data-access helpers
    services/            auth, RBAC, OAuth, policy, audit, analytics
  alembic/               migrations
  tests/                 pytest coverage
frontend/
  app/                   Next.js pages
  components/            layout, dashboard, tables, forms, charts, UI
  hooks/                 TanStack Query hooks
  lib/                   API and auth helpers
sdk/
  python/                identity client example
  javascript/            SDK-style usage example
```

## Skills demonstrated

- Platform identity architecture
- Tenant isolation and organization membership modeling
- RBAC and permission graph design
- Secure API key and refresh-token storage patterns
- OAuth provider flow modeling
- Policy evaluation and guardrail design
- Audit logging and security event observability
- Async FastAPI + SQLAlchemy 2.0 implementation
- Fullstack dashboard composition and CI-ready monorepo delivery

<!-- lead-level-notes:start -->

## Lead-Level Architecture Notes

### Problem

SaaS teams need a coherent identity layer for users, tenants, sessions, roles, permissions, API keys, OAuth clients, audit logs, and security monitoring. If each app owns these concerns separately, access control and incident review become inconsistent.

### Solution

The platform provides JWT auth, refresh-token sessions, organizations, tenants, applications, RBAC, API key rotation/revocation, OAuth mock flows, security events, audit logs, policies, analytics, and a dashboard. It treats identity as a platform service with clear security and operational boundaries.

### Architecture Overview

This is a portfolio/simulation project, but it is structured around the same boundaries a production team would care about:

- Frontend/client: Next.js frontend.
- Backend API: FastAPI routes stay thin and delegate business rules to services.
- Database: PostgreSQL is the source of truth for relational state, ownership, and auditability.
- Redis: Used where the project needs queues, Pub/Sub, cache-ready paths, or rate-limit-ready primitives.
- Background jobs: The current project does not need workers for core IAM flows. Expired-session cleanup and security digests would be good candidates for scheduled jobs.
- Integrations: Mock providers are kept behind service boundaries so real vendors can be added without changing API contracts.
- Runtime flow: Requests validate identity and tenant access first, then call services that persist state, emit logs, and enqueue async work when needed.

Key components:

- Next.js IAM dashboard
- FastAPI identity API
- PostgreSQL for users, tenants, roles, sessions, API keys, OAuth codes, events, and audit logs
- Redis-ready runtime for rate limiting or cache
- Mock OAuth provider flow
- Policy service for sensitive access decisions

### Mermaid Diagrams

#### System Overview

```mermaid
flowchart LR
  Frontend[Next.js dashboard] --> API[FastAPI backend]
  SDK[SDKs or integrations] --> API
  API --> DB[(PostgreSQL)]
  API --> Redis[(Redis)]
  API --> Logs[Audit and execution logs]
  Redis --> Async[Workers or realtime consumers]
  Async --> DB
  API --> Mock[Mock external integrations]
```

#### Authentication and Access Flow

```mermaid
sequenceDiagram
  participant Browser
  participant API
  participant Auth as Auth service
  participant DB as PostgreSQL
  participant RBAC
  Browser->>API: POST /auth/login
  API->>Auth: Verify password hash
  Auth->>DB: Create session and refresh token hash
  Auth->>Browser: Return JWT access token and refresh token
  Browser->>API: Call protected endpoint
  API->>RBAC: Check role and permission
  RBAC->>DB: Read tenant membership and permissions
  API->>DB: Write security or audit event when needed
```

### Lead-Level Engineering Decisions

- FastAPI keeps the API surface explicit, typed, and easy to document through OpenAPI.
- PostgreSQL is used for durable relational state because the core domain depends on ownership, filtering, constraints, and audit history.
- Service and repository layers keep route handlers small and make permission checks, workflows, and business rules easier to test.
- Redis is used for lightweight async coordination, Pub/Sub, cache-ready access patterns, or rate limiting depending on the product shape.
- Pydantic schemas define clear input/output contracts and avoid leaking ORM details into HTTP responses.
- Docker Compose keeps the local runtime close to a real deployment without hiding the moving parts.
- The project would need Kafka or another event stream when message volume, replay, ordering, or cross-service consumers outgrow Redis queues or Pub/Sub.
- Kubernetes would make sense once multiple API/worker replicas, autoscaling, secrets management, and rollout strategy become operational concerns.
- Object storage becomes necessary when user-uploaded files, exports, or artifacts should not live on local disk.

### Production Considerations

- Rate limiting should be applied to authentication, public ingestion, webhook, and API-key protected endpoints.
- Important POST endpoints should support idempotency keys when clients may retry after timeouts.
- Workers should record retry attempts, terminal failures, and enough context for support/debugging.
- Structured logging should include request IDs, actor IDs, tenant/workspace IDs, and resource IDs where safe.
- Health checks should distinguish process health from dependency readiness for database, Redis, and workers.
- Error responses should stay consistent and avoid leaking internal exception details.
- Pagination and filtering should be mandatory for list endpoints that can grow with customer usage.
- Validation should happen at the API boundary and again inside domain services for sensitive state transitions.
- Audit logs should be append-only from the application's point of view and easy to filter by actor/action/resource.

### Security Considerations

- JWT secrets and database credentials belong in environment variables or a secret manager, never in source code.
- Passwords should be hashed with a slow password hashing algorithm and never logged.
- API keys should be shown only once, stored hashed, scoped to the smallest useful surface, and revocable.
- RBAC or workspace membership checks should happen before returning or mutating tenant-owned resources.
- Tenant/workspace isolation should be tested with explicit cross-tenant access attempts.
- Input validation should cover request bodies, path parameters, uploaded files, and integration payloads.
- Safe defaults matter: deny by default, keep production actions stricter, and prefer explicit allow lists.
- The most important security boundary in this project is password hashing, refresh-token rotation, RBAC, and tenant isolation.

### Observability

- Request logs should capture method, path, status, latency, and correlation ID.
- Domain logs should capture state transitions such as queued, processing, completed, failed, revoked, or retried.
- Audit logs explain who changed what and when.
- Metrics/analytics endpoints provide a product-facing view of usage, failure rates, and operational health.
- `/health` gives a basic load balancer check; production would add dependency checks and build/version metadata.
- Error tracking can be mocked locally, but production should send exceptions to Sentry or a similar system.
- Realtime log streams, where present, are for operator feedback and should not replace persisted logs.

### Scaling Strategy

- MVP: one API instance, one PostgreSQL database, one Redis instance, and one worker process is enough to validate the product shape.
- Next step: run multiple API replicas, separate worker queues by workload, and add indexes for tenant ID, status, timestamps, and foreign keys.
- Caching: cache read-heavy reference data carefully and keep invalidation tied to writes or versioned configs.
- Queues: keep short jobs on Redis; move to Kafka, Redpanda, or a managed queue when replay, ordering, or long retention are needed.
- Database: use connection pooling, query plans, and read replicas before introducing unnecessary data stores.
- Horizontal scaling should preserve tenant isolation, idempotency, and clear ownership of background jobs.
- This system would most likely need a stronger event backbone when multi-tenant auth traffic, enterprise SSO, or high-volume audit events.

### Future Improvements

- Add SAML/OIDC provider integrations
- Add device trust and MFA
- Add OpenTelemetry and SIEM export for security events
- Kubernetes manifests or Helm charts once runtime topology matters.
- OpenTelemetry traces across API, workers, database calls, and external integrations.
- Sentry or another error tracker for production exception triage.
- Prometheus and Grafana dashboards for latency, queue depth, throughput, and failure rates.
- More contract and integration tests around permission boundaries and failure paths.

<!-- lead-level-notes:end -->
