# 02 — Tech Stack

> Every major tool, and the reason it was chosen. Versions reflect what is current as of **2026**; pin exact versions in lockfiles.

---

## 1. At a glance

| Layer | Technology |
|-------|------------|
| Frontend framework | **Next.js 15** (App Router) + **React 19** + **TypeScript 5** |
| Styling | **Tailwind CSS v4** + **shadcn/ui** (Radix primitives) |
| Animation | **Framer Motion** |
| Client state | **TanStack Query** (server state) + **Zustand** (UI state) |
| Forms & validation | **react-hook-form** + **Zod** |
| Graph viz | **react-force-graph** (or **Cytoscape.js**) |
| Charts | **Recharts** |
| Backend framework | **FastAPI** (Python 3.12) |
| Data validation | **Pydantic v2** + **pydantic-settings** |
| ORM / DB access | **SQLAlchemy 2.0** (async) + **Alembic** |
| Database | **PostgreSQL 16** + **pgvector** |
| Cache / sessions | **Redis 7** |
| Auth | **JWT** (PyJWT) + **argon2** (passlib) + httpOnly cookies |
| AI SDKs | **cerebras-cloud-sdk**, **groq**, **google-genai** (+ optional OpenAI SDK) |
| Server | **Uvicorn** (dev) + **Gunicorn**/Uvicorn workers (prod) |
| Containers | **Docker** + **Docker Compose** |
| CI/CD | **GitHub Actions** |
| Hosting | **Vercel** (frontend) + **Render/Railway/Fly.io** (backend) + **Neon/Supabase** (DB) + **Upstash** (Redis), or a single **VPS** |
| Errors/monitoring | **Sentry** + **OpenTelemetry** |

---

## 2. Frontend choices & rationale

### Next.js 15 (App Router) + React 19
- **Why:** Best-in-class React framework. SSG/ISR for fast, SEO-friendly **landing pages**; client components for the **interactive dashboard**. Built-in routing, image optimization, and great Vercel deploy story.
- **Alternatives considered:** Vite + React Router (less batteries-included for SEO), Remix (great, but Next has broader ecosystem/hosting).

### TypeScript
- **Why:** Type safety across a large UI; pairs with backend types for end-to-end safety (generate a typed client from the OpenAPI schema).

### Tailwind CSS v4 + shadcn/ui
- **Why:** Tailwind gives consistent, fast styling; **shadcn/ui** provides accessible, unstyled-then-themed components (Radix under the hood) you **own in your codebase** (copy-in, not a dependency black box). Perfect for a custom, professional design system — and it can faithfully recreate the prototype's "metallic dark" theme.
- **Alternatives:** MUI / Chakra (heavier, more opinionated visuals).

### Framer Motion
- **Why:** Declarative, production-grade animations (page transitions, graph node motion, micro-interactions) that make the product feel premium.

### TanStack Query + Zustand
- **Why:** TanStack Query handles caching, refetching, and optimistic updates for **server data** (nodes, edges, chat). Zustand handles lightweight **UI state** (sidebar open, theme, active filters). Avoids Redux boilerplate.

### react-hook-form + Zod
- **Why:** Performant forms with schema validation; the **same Zod schemas** can validate auth, node forms, and settings, and mirror backend Pydantic models.

### react-force-graph (graph) + Recharts (charts)
- **Why:** The prototype draws a circular Plotly graph. A **force-directed** graph (`react-force-graph` 2D/3D, canvas/WebGL) scales better and feels alive. Recharts covers the dashboard's distribution/metrics visuals with a clean React API.
- **Alternative:** **Cytoscape.js** if you need advanced graph layouts/analytics (centrality, clustering).

---

## 3. Backend choices & rationale

### FastAPI (Python 3.12)
- **Why:** The prototype is Python; the AI/embedding ecosystem is Python-first. FastAPI is async, fast, auto-generates **OpenAPI docs**, and integrates cleanly with Pydantic. Keeps continuity with existing `app.py` logic.
- **Alternative:** Node/NestJS (would unify language with frontend) — but loses Python AI ecosystem and the prototype's logic.

### Pydantic v2 + pydantic-settings
- **Why:** Fast validation/serialization for request/response models and typed config from environment variables.

### SQLAlchemy 2.0 (async) + Alembic
- **Why:** Mature async ORM; Alembic gives versioned, reviewable migrations. Works great with Postgres + pgvector (via `pgvector` Python package).

### PostgreSQL 16 + pgvector
- **Why:** One database for **relational data and vectors** — simpler ops than running a separate vector DB for v1. `pgvector` supports cosine/L2/inner-product and HNSW/IVFFlat indexes. Full-text search (`tsvector`) + vector = **hybrid search**.
- **Alternatives:** Qdrant/Weaviate/Pinecone (dedicated vector DBs) — adopt later if scale demands.

### Redis 7
- **Why:** AI response caching (cut cost & latency), rate-limiting counters, session/refresh denylist, and a simple job queue for embedding generation.

### Auth: JWT + argon2
- **Why:** Stateless, scalable auth. **argon2** is the current recommended password hash. Access token short-lived, refresh token rotated; both in **httpOnly Secure cookies** to mitigate XSS token theft. OAuth (Google) added via Authlib when needed.

---

## 4. AI stack (the core ask: Cerebras + Groq + Gemini)

| Provider | Python SDK | API style | Best for | Example models |
|----------|-----------|-----------|----------|----------------|
| **Cerebras** | `cerebras-cloud-sdk` | OpenAI-compatible (`https://api.cerebras.ai/v1`) | Ultra-fast chat/summary/tagging | `llama-3.3-70b`, `qwen-3-32b`, `gpt-oss-120b` |
| **Groq** | `groq` (or OpenAI SDK) | OpenAI-compatible (`https://api.groq.com/openai/v1`) | Ultra-fast, tool use, structured output | `llama-3.3-70b-versatile`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b` |
| **Gemini** | `google-genai` | Google GenAI | Long context (1M), reasoning, embeddings, multimodal | `gemini-2.5-pro`, `gemini-2.5-flash`, `gemini-2.5-flash-lite` |

- A custom **LLM Router** wraps all three behind one interface with **automatic fallback** and **health checks** — see [AI Integration](./06-ai-integration.md).
- **Embeddings:** Gemini embeddings (`text-embedding-004` / `gemini-embedding`) **or** local `sentence-transformers` (e.g., `all-MiniLM-L6-v2`) for zero-cost, offline-friendly vectors. Choose one and keep dimensions consistent in pgvector.

> ⚠️ **Model names change.** Always read the current model list from each provider's docs/console before pinning. Treat the names above as representative defaults, configurable via env vars.

---

## 5. Tooling & quality

| Purpose | Frontend | Backend |
|---------|----------|---------|
| Package manager | `pnpm` | `uv` (or `pip` + `venv`) |
| Lint | ESLint | Ruff |
| Format | Prettier | Black + Ruff format |
| Type check | `tsc` | mypy / pyright |
| Test | Vitest + Playwright (e2e) | pytest + httpx |
| Pre-commit | husky + lint-staged | pre-commit hooks |
| API types | Generate TS client from backend OpenAPI (`openapi-typescript`) | — |

---

## 6. Why this stack is "modern & professional"

- **End-to-end type safety**: Zod ↔ TypeScript ↔ OpenAPI ↔ Pydantic.
- **Edge-fast UI**: Next.js + Vercel CDN for marketing; streaming AI for the app.
- **One DB for data + vectors**: less ops surface, hybrid search built in.
- **Vendor-resilient AI**: three providers, automatic fallback, no lock-in.
- **Cloud-portable**: Docker everywhere → run on Vercel + managed services **or** a single VPS.

---

Next: **[03 — Database Schema](./03-database-schema.md)**
