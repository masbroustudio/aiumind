# 13 — Environment Reference

> Every environment variable, what it does, and a safe default. Backend reads these via `pydantic-settings`; the frontend only sees `NEXT_PUBLIC_*`.

> **Never commit real secrets.** Keep a committed `.env.example` (placeholders) and a local, git-ignored `.env`.

---

## 1. Core / app

| Variable | Example | Description |
|----------|---------|-------------|
| `APP_ENV` | `development` | `development` \| `staging` \| `production` |
| `APP_NAME` | `NexusMind` | Display name |
| `BACKEND_BASE_URL` | `http://localhost:8000` | Backend's own public URL |
| `FRONTEND_BASE_URL` | `http://localhost:3000` | Used for CORS allow-list, email links |
| `LOG_LEVEL` | `info` | `debug` \| `info` \| `warning` \| `error` |

## 2. Database & cache

| Variable | Example | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://nexus:nexus@localhost:5432/nexusmind` | Async SQLAlchemy DSN |
| `DB_POOL_SIZE` | `10` | Connection pool size |
| `DB_MAX_OVERFLOW` | `20` | Extra connections beyond pool |
| `REDIS_URL` | `redis://localhost:6379/0` | Cache/sessions/rate-limit (`rediss://` for TLS) |

## 3. Auth / security

| Variable | Example | Description |
|----------|---------|-------------|
| `JWT_SECRET` | _(48+ random chars)_ | Signs JWTs. **Required.** Rotate per env |
| `JWT_ALGORITHM` | `HS256` | Or RS256 with a key pair |
| `ACCESS_TOKEN_TTL_MIN` | `15` | Access token lifetime (minutes) |
| `REFRESH_TOKEN_TTL_DAYS` | `14` | Refresh token lifetime (days) |
| `COOKIE_DOMAIN` | `.yourdomain.com` | Cookie scope in prod (empty for localhost) |
| `COOKIE_SECURE` | `true` | `true` in prod (HTTPS only) |
| `COOKIE_SAMESITE` | `lax` | `lax` (same domain) or `none` (cross-site, needs Secure) |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated allow-list |
| `BYOK_ENCRYPTION_KEY` | _(base64 key)_ | Encrypts user-provided AI keys at rest |

## 4. AI providers

| Variable | Example | Description |
|----------|---------|-------------|
| `AI_PROVIDER_ORDER` | `cerebras,groq,gemini` | Fallback chain order |
| `CEREBRAS_API_KEY` | `csk-...` | Cerebras Cloud key |
| `CEREBRAS_MODEL` | `llama-3.3-70b` | Default Cerebras model |
| `CEREBRAS_BASE_URL` | `https://api.cerebras.ai/v1` | OpenAI-compatible base |
| `GROQ_API_KEY` | `gsk_...` | Groq key |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Default Groq model |
| `GROQ_BASE_URL` | `https://api.groq.com/openai/v1` | OpenAI-compatible base |
| `GEMINI_API_KEY` | `AIza...` | Google AI Studio key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Default Gemini model |
| `AI_REQUEST_TIMEOUT_S` | `60` | Per-call timeout before fallback |
| `AI_MAX_TOKENS` | `1024` | Default max output tokens |
| `AI_CACHE_TTL_S` | `3600` | Redis cache TTL for idempotent AI calls |

> Model names are configurable defaults — confirm against each provider's current model list before pinning. At least one provider key must be set.

## 5. Embeddings / RAG

| Variable | Example | Description |
|----------|---------|-------------|
| `EMBEDDING_PROVIDER` | `gemini` | `gemini` \| `local` |
| `EMBEDDING_MODEL` | `text-embedding-004` | Or a sentence-transformers model (`all-MiniLM-L6-v2`) |
| `EMBEDDING_DIM` | `768` | **Must match** model output and the `VECTOR(N)` column |
| `RAG_TOP_K` | `8` | Chunks retrieved before fusion/rerank |
| `RAG_MIN_SCORE` | `0.25` | Drop matches below this similarity |
| `RAG_CONTEXT_TOKEN_BUDGET` | `4000` | Max tokens of retrieved context |
| `CHUNK_SIZE_TOKENS` | `600` | Chunk size when splitting node content |
| `CHUNK_OVERLAP_TOKENS` | `80` | Overlap between chunks |
| `CHAT_MEMORY_TURNS` | `8` | Recent messages kept in working memory |

## 6. Rate limiting

| Variable | Example | Description |
|----------|---------|-------------|
| `RATE_LIMIT_GLOBAL_PER_MIN` | `100` | Per IP |
| `RATE_LIMIT_AUTH_PER_MIN` | `10` | Per IP on `/auth/*` |
| `RATE_LIMIT_AI_PER_MIN` | `20` | Per user on AI endpoints |
| `USER_DAILY_TOKEN_BUDGET` | `200000` | Soft cap on AI tokens/user/day |

## 7. Email (verification / reset)

| Variable | Example | Description |
|----------|---------|-------------|
| `SMTP_HOST` | `smtp.provider.com` | Mail server (or use a transactional API) |
| `SMTP_PORT` | `587` | |
| `SMTP_USER` / `SMTP_PASSWORD` | `...` | Credentials |
| `EMAIL_FROM` | `no-reply@yourdomain.com` | Sender |

## 8. Observability

| Variable | Example | Description |
|----------|---------|-------------|
| `SENTRY_DSN` | `https://...` | Error tracking (backend + frontend) |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `http://collector:4317` | Tracing export |
| `ENABLE_METRICS` | `true` | Expose `/metrics` |

## 9. Frontend (public — bundled into the browser!)

| Variable | Example | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8000/api/v1` | Backend API base |
| `NEXT_PUBLIC_APP_NAME` | `NexusMind` | Branding |
| `NEXT_PUBLIC_SENTRY_DSN` | `https://...` | Frontend error tracking (optional) |
| `NEXT_PUBLIC_ENABLE_ANALYTICS` | `false` | Toggle analytics |

> ⚠️ Anything prefixed `NEXT_PUBLIC_` is **shipped to the browser**. Never put a secret behind that prefix.

---

## 10. `.env.example` (consolidated)

```env
# ── App ──
APP_ENV=development
APP_NAME=NexusMind
BACKEND_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:3000
LOG_LEVEL=info

# ── Database & cache ──
DATABASE_URL=postgresql+asyncpg://nexus:nexus@localhost:5432/nexusmind
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
REDIS_URL=redis://localhost:6379/0

# ── Auth ──
JWT_SECRET=change-me-please-use-a-long-random-string
JWT_ALGORITHM=HS256
ACCESS_TOKEN_TTL_MIN=15
REFRESH_TOKEN_TTL_DAYS=14
COOKIE_DOMAIN=
COOKIE_SECURE=false
COOKIE_SAMESITE=lax
CORS_ORIGINS=http://localhost:3000
BYOK_ENCRYPTION_KEY=

# ── AI providers (set at least one key) ──
AI_PROVIDER_ORDER=cerebras,groq,gemini
CEREBRAS_API_KEY=
CEREBRAS_MODEL=llama-3.3-70b
CEREBRAS_BASE_URL=https://api.cerebras.ai/v1
GROQ_API_KEY=
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_BASE_URL=https://api.groq.com/openai/v1
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
AI_REQUEST_TIMEOUT_S=60
AI_MAX_TOKENS=1024
AI_CACHE_TTL_S=3600

# ── Embeddings / RAG ──
EMBEDDING_PROVIDER=local
EMBEDDING_MODEL=all-MiniLM-L6-v2
EMBEDDING_DIM=384
RAG_TOP_K=8
RAG_MIN_SCORE=0.25
RAG_CONTEXT_TOKEN_BUDGET=4000
CHUNK_SIZE_TOKENS=600
CHUNK_OVERLAP_TOKENS=80
CHAT_MEMORY_TURNS=8

# ── Rate limiting ──
RATE_LIMIT_GLOBAL_PER_MIN=100
RATE_LIMIT_AUTH_PER_MIN=10
RATE_LIMIT_AI_PER_MIN=20
USER_DAILY_TOKEN_BUDGET=200000

# ── Email ──
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
EMAIL_FROM=no-reply@example.com

# ── Observability ──
SENTRY_DSN=
OTEL_EXPORTER_OTLP_ENDPOINT=
ENABLE_METRICS=true

# ── Frontend (PUBLIC — no secrets!) ──
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_APP_NAME=NexusMind
NEXT_PUBLIC_SENTRY_DSN=
NEXT_PUBLIC_ENABLE_ANALYTICS=false
```

---

That's the full documentation set. Back to the **[index](./README.md)** · or revisit the **[Masterplan](./00-masterplan.md)**.
