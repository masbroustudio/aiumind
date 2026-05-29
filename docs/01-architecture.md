# 01 — System Architecture

> How the pieces fit together: components, data flow, and repository layout.

---

## 1. Architecture style

A **decoupled client/server** architecture (not a monolith, not microservices):

- **Frontend**: Next.js app (SSR/SSG for marketing + client-rendered app shell for the dashboard).
- **Backend**: a single FastAPI service, internally layered (API → Services → Repositories → DB). Easy to split later if needed.
- **Stateless API**: auth via signed tokens; all state in Postgres/Redis so the API can scale horizontally.
- **AI as a sub-system**: an `LLM Router` module inside the backend isolates all provider logic.

This keeps v1 simple to operate (two deployables) while leaving clean seams for future extraction (e.g., a dedicated "AI worker" service).

---

## 2. System diagram

```
                          ┌─────────────────────────────────────────────┐
                          │                  BROWSER                     │
                          │   Landing • Auth • Dashboard (Next.js/React) │
                          └───────────────┬─────────────────────────────┘
                                          │ HTTPS (JSON REST + SSE)
                                          │ httpOnly cookie (access/refresh JWT)
                          ┌───────────────▼─────────────────────────────┐
                          │             NEXT.JS (Vercel/Node)            │
                          │  • Marketing pages (SSG/ISR)                 │
                          │  • App routes (client components)            │
                          │  • Route handlers / BFF proxy (optional)     │
                          └───────────────┬─────────────────────────────┘
                                          │ HTTPS
                          ┌───────────────▼─────────────────────────────┐
                          │            FASTAPI BACKEND (ASGI)            │
                          │                                              │
                          │  Routers ─▶ Services ─▶ Repositories         │
                          │     │           │                           │
                          │     │           ├─▶ Auth (JWT, argon2)       │
                          │     │           ├─▶ Nodes / Edges / Search   │
                          │     │           ├─▶ Embeddings               │
                          │     │           └─▶ LLM Router ──────────┐   │
                          │     │                                    │   │
                          └─────┼────────────────┬───────────────────┼───┘
                                │                │                   │
                  ┌─────────────▼──┐   ┌─────────▼────────┐   ┌──────▼───────────────┐
                  │ PostgreSQL 16  │   │     Redis        │   │   AI PROVIDERS       │
                  │  + pgvector    │   │  cache/sessions  │   │  Cerebras (fast)     │
                  │  users, nodes, │   │  rate-limit,     │   │  Groq    (fast)      │
                  │  edges, chunks,│   │  job queue       │   │  Gemini  (reasoning) │
                  │  threads, msgs │   │                  │   │                      │
                  └────────────────┘   └──────────────────┘   └──────────────────────┘
```

---

## 3. Component responsibilities

### Frontend (Next.js)
- Renders marketing/landing pages (static, SEO-optimized).
- Renders the authenticated app (dashboard, nodes, graph, AI chat, search, settings).
- Holds **no secrets**. Talks to the backend with cookies.
- Manages client state (TanStack Query for server state, Zustand for UI state).
- Streams AI tokens from the backend SSE endpoint and renders them progressively.

### Backend (FastAPI)
- **Routers** (`/api/v1/...`): HTTP surface, request/response validation (Pydantic).
- **Services**: business logic (e.g., "create node → embed content → store vector").
- **Repositories**: data access (SQLAlchemy async sessions).
- **Auth**: register/login, password hashing (argon2), JWT issue/verify, refresh rotation.
- **LLM Router**: provider selection, fallback, streaming, retries, cost/latency logging.
- **Embeddings service**: turns text into vectors for semantic search & RAG.
- **Background tasks**: embedding generation, re-indexing (FastAPI background tasks or a worker + Redis queue).

### PostgreSQL + pgvector
- Relational source of truth: users, nodes, edges, chat threads/messages.
- `pgvector` column on `node_chunks` for semantic search & RAG retrieval.

### Redis
- Response cache for AI calls (hash of prompt+model → result).
- Session/refresh-token denylist, rate-limiting counters.
- Optional background job queue (e.g., with `arq` or `rq`).

### AI providers
- **Cerebras** & **Groq**: ultra-low-latency inference for chat, summaries, tags.
- **Gemini**: long-context reasoning, multimodal (future), and embeddings.

---

## 4. Request flows

### 4.1 Create a node (with auto-embedding)
```
1. UI POST /api/v1/nodes  { title, content, node_type, tags }
2. Router validates → NodeService.create()
3. Insert node row in Postgres
4. Background task: chunk content → EmbeddingService → store vectors in node_chunks
5. Return created node (201). UI updates cache (TanStack Query invalidation).
```

### 4.2 RAG chat (streaming)
```
1. UI POST /api/v1/chat/stream  { thread_id, question }   (EventSource/fetch stream)
2. ChatService:
   a. Embed the question
   b. Vector search node_chunks (user-scoped) → top-k relevant chunks
   c. Build context + load recent thread messages (memory)
   d. LLM Router picks provider (Cerebras → Groq → Gemini fallback)
   e. Stream tokens back as SSE events
3. On completion: persist user msg + assistant msg + cited node IDs
4. UI renders tokens live + shows citations
```

### 4.3 Auth (login)
```
1. UI POST /api/v1/auth/login { email, password }
2. Verify argon2 hash → issue access JWT (short) + refresh JWT (long)
3. Set both as httpOnly, Secure, SameSite cookies
4. Subsequent requests carry cookies; access token refreshed via /auth/refresh
```

See [API Design](./04-api-design.md) for full endpoint contracts and [Memory & RAG](./07-memory-and-rag.md) for the retrieval detail.

---

## 5. Repository layout (monorepo)

A single repo with clear boundaries. Recommended: **pnpm workspace + a Python backend dir**.

```
aiumind/
├── docs/                      # ← this documentation set
├── app.py                     # legacy Streamlit prototype (kept for reference)
├── requirements.txt           # legacy
│
├── frontend/                  # Next.js 15 app
│   ├── src/
│   │   ├── app/               # App Router
│   │   │   ├── (marketing)/   # landing, pricing, about
│   │   │   ├── (auth)/        # login, register, reset
│   │   │   └── (app)/         # dashboard, nodes, graph, chat, search, settings
│   │   ├── components/        # ui/ (shadcn), shared/, graph/, chat/
│   │   ├── lib/               # api client, auth, utils
│   │   ├── hooks/             # custom hooks
│   │   └── stores/            # zustand stores
│   ├── public/
│   ├── package.json
│   └── next.config.ts
│
├── backend/                   # FastAPI app
│   ├── app/
│   │   ├── main.py            # ASGI entrypoint
│   │   ├── core/              # config, security, logging, deps
│   │   ├── api/v1/            # routers: auth, nodes, edges, search, chat, ai, users
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # business logic
│   │   ├── repositories/      # data access
│   │   ├── ai/                # llm router, providers/, prompts, embeddings
│   │   └── db/                # session, base, init
│   ├── alembic/               # migrations
│   ├── tests/
│   ├── pyproject.toml
│   └── Dockerfile
│
├── infra/
│   ├── docker-compose.yml     # local: db, redis, backend, frontend
│   ├── docker-compose.prod.yml
│   └── caddy/ or nginx/       # reverse proxy config (VPS option)
│
├── .github/workflows/         # CI/CD
├── .env.example
└── README.md
```

> **Note on the legacy app:** `app.py` stays in the repo as the behavioral reference during the rebuild. It can be removed once the dashboard reaches feature parity (see [Roadmap](./09-roadmap.md), Phase 7).

---

## 6. Environments

| Environment | Frontend | Backend | DB | Purpose |
|-------------|----------|---------|----|---------| 
| **local** | `localhost:3000` | `localhost:8000` | Docker Postgres/Redis | development |
| **preview** | Vercel preview URL | Render/Railway preview | Neon branch | per-PR review |
| **production** | custom domain | managed service / VPS | managed Postgres | live |

---

## 7. Cross-cutting concerns

| Concern | Approach | Doc |
|---------|----------|-----|
| AuthN/Z | JWT (access+refresh), httpOnly cookies, per-user row scoping | [Security](./12-security.md) |
| Config | `pydantic-settings` from env; `.env.example` documents all | [Env Reference](./13-env-reference.md) |
| Errors | Consistent JSON error envelope, request IDs | [API Design](./04-api-design.md) |
| Logging | Structured JSON logs (`structlog`), correlation IDs | [Deployment](./11-deployment.md) |
| Observability | Sentry (errors), OpenTelemetry traces, `/health` & `/metrics` | [Deployment](./11-deployment.md) |
| Rate limiting | Redis token bucket per user/IP, stricter on AI endpoints | [Security](./12-security.md) |
| Migrations | Alembic, versioned, run on deploy | [Database](./03-database-schema.md) |

---

Next: **[02 — Tech Stack](./02-tech-stack.md)**
