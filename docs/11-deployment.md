# 11 — Deployment

> From local Docker to production. Three viable paths, plus CI/CD, backups, and monitoring.

---

## 1. Deployment options at a glance

| Option | Frontend | Backend | DB | Redis | Best for |
|--------|----------|---------|----|----|----------|
| **A. Managed (recommended)** | Vercel | Render / Railway / Fly.io | Neon / Supabase | Upstash | Fastest to production, low ops |
| **B. Single VPS** | Docker + Caddy | Docker | Docker Postgres | Docker Redis | Full control, lowest cost |
| **C. Kubernetes** | container | container | managed/operator | managed/operator | Scale / enterprise (later) |

Start with **A** for v1; move to **B/C** if cost or control demands it.

---

## 2. Option A — Managed services

### Frontend → Vercel
- Connect the GitHub repo; set project root to `frontend/`.
- Env: `NEXT_PUBLIC_API_BASE_URL=https://api.yourdomain.com/api/v1`.
- Auto-deploys on push; preview deployments per PR.
- Add the custom domain; Vercel handles TLS + CDN.

### Backend → Render / Railway / Fly.io
- Deploy `backend/` as a Docker service.
- Set all backend env vars (DB, Redis, JWT, AI keys) in the platform's secret store.
- Start command (prod): Gunicorn with Uvicorn workers:
  ```bash
  gunicorn app.main:app -k uvicorn.workers.UvicornWorker -w 4 -b 0.0.0.0:8000
  ```
- Run migrations on deploy (release command / pre-deploy hook): `alembic upgrade head`.
- Expose at `api.yourdomain.com`.

### Database → Neon or Supabase (Postgres + pgvector)
- Both support the `pgvector` extension. Enable it: `CREATE EXTENSION IF NOT EXISTS vector;`
- Use connection pooling; set `DATABASE_URL` accordingly (async driver `postgresql+asyncpg://`).
- Enable automated backups / PITR.

### Redis → Upstash
- Serverless Redis; set `REDIS_URL` (TLS `rediss://`).

### CORS / cookies across domains
- Backend `api.yourdomain.com`, frontend `app.yourdomain.com` (or apex).
- Set cookies `Secure`, `HttpOnly`, `SameSite=None` (cross-site) **or** put both behind one domain via a proxy to use `SameSite=Lax`.
- Configure CORS allow-list + `allow_credentials=True`.

---

## 3. Option B — Single VPS (Docker Compose + reverse proxy)

A cost-effective all-in-one box (e.g., 2–4 vCPU / 4–8 GB RAM).

```
Internet ─▶ Caddy/Traefik (TLS, :443) ─▶ frontend:3000
                                     └─▶ backend:8000 ─▶ db:5432 / redis:6379
```

- Use `infra/docker-compose.prod.yml` (no bind-mount source, built images, no `--reload`).
- **Caddy** gives automatic HTTPS with a tiny config:
  ```
  app.yourdomain.com { reverse_proxy frontend:3000 }
  api.yourdomain.com { reverse_proxy backend:8000 }
  ```
- Persist `pgdata` volume; schedule `pg_dump` backups (cron) to object storage.
- Deploy/update:
  ```bash
  git pull
  docker compose -f infra/docker-compose.prod.yml up -d --build
  docker compose -f infra/docker-compose.prod.yml exec backend alembic upgrade head
  ```

### Production Dockerfiles (reference)
**Backend** — multi-stage, non-root:
```dockerfile
FROM python:3.12-slim AS base
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY pyproject.toml ./
RUN pip install uv && uv pip install --system .
COPY . .
RUN useradd -m app && chown -R app /app
USER app
CMD ["gunicorn","app.main:app","-k","uvicorn.workers.UvicornWorker","-w","4","-b","0.0.0.0:8000"]
```
**Frontend** — Next.js standalone:
```dockerfile
FROM node:22-alpine AS deps
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN corepack enable && pnpm i --frozen-lockfile
FROM node:22-alpine AS build
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN corepack enable && pnpm build
FROM node:22-alpine AS run
WORKDIR /app
ENV NODE_ENV=production
COPY --from=build /app/.next/standalone ./
COPY --from=build /app/.next/static ./.next/static
COPY --from=build /app/public ./public
EXPOSE 3000
CMD ["node","server.js"]
```
(Enable `output: "standalone"` in `next.config.ts`.)

---

## 4. CI/CD (GitHub Actions)

Pipeline stages:

```
on: push / pull_request
jobs:
  lint-test:
    - frontend: pnpm install, lint, type-check, vitest
    - backend:  uv sync, ruff, mypy, pytest (with a Postgres+Redis service container)
  build:
    - build frontend & backend Docker images (on main)
  deploy:
    - push images to registry (GHCR)
    - trigger platform deploy (Vercel auto / Render deploy hook / SSH compose pull on VPS)
    - run `alembic upgrade head`
```

- Protect `main`; require green CI + review before merge.
- Use **GitHub Environments** with required secrets per environment (staging/prod).
- Tag releases; keep the ability to roll back to a previous image.

Example service container snippet for backend tests:
```yaml
services:
  postgres:
    image: pgvector/pgvector:pg16
    env: { POSTGRES_USER: test, POSTGRES_PASSWORD: test, POSTGRES_DB: test }
    ports: ["5432:5432"]
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
```

---

## 5. Configuration & secrets in prod

- **Never** commit secrets. Use the platform secret store / GitHub Actions secrets / a manager (Doppler, AWS Secrets Manager).
- Rotate `JWT_SECRET` and AI keys periodically; support key rotation without downtime.
- Separate keys per environment (staging vs prod).
- See [Environment Reference](./13-env-reference.md) and [Security](./12-security.md).

---

## 6. Observability & ops

| Concern | Tool / approach |
|---------|-----------------|
| Errors | Sentry (frontend + backend) |
| Tracing | OpenTelemetry → your APM/collector |
| Metrics | `/metrics` (Prometheus) + Grafana dashboards |
| Logs | Structured JSON (`structlog`) → platform log drain |
| Uptime | Health check pings (`/health`) + alerting |
| AI cost | `usage_events` table → dashboard; budget alerts |

`/health` should check DB connectivity, Redis, and (lightly) provider reachability so load balancers route correctly.

---

## 7. Backups & disaster recovery

- **DB:** automated daily snapshots + PITR (managed) or scheduled `pg_dump` to object storage (VPS). Test restores quarterly.
- **User data export:** `/me/export` gives users portability and doubles as a logical backup.
- **Runbook:** document restore steps, on-call contacts, and a rollback procedure.

---

## 8. Scaling notes (when you grow)

- Backend is **stateless** → scale horizontally (more workers/instances) behind a load balancer.
- Move embedding generation to a dedicated **worker** + Redis queue if writes spike.
- Add read replicas for Postgres; tune pgvector index (HNSW params) as data grows.
- If vector volume gets very large, consider a dedicated vector DB (Qdrant/Weaviate) — the `node_chunks` abstraction makes this swap localized.
- Cache hot AI responses aggressively in Redis to cut provider spend.

---

## 9. Go-live checklist

- [ ] Custom domains + TLS for `app.` and `api.`
- [ ] All secrets set in prod secret store; none in code
- [ ] `alembic upgrade head` applied; `pgvector` enabled
- [ ] CORS + cookie settings verified across domains
- [ ] Rate limiting + security headers enabled
- [ ] Sentry + logs + uptime alerts wired
- [ ] Backups enabled and a restore tested
- [ ] At least one AI provider key valid; fallback verified by simulating an outage
- [ ] Load test of `/chat/stream`; token budgets tuned
- [ ] Legal pages (privacy/terms) published

---

Next: **[12 — Security & Compliance](./12-security.md)**
