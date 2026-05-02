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
