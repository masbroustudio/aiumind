# 09 — Roadmap (Step-by-Step)

> The "langkah-langkah" deliverable. A phased plan where **each phase ships an end-to-end usable slice**. Estimates assume one focused full-stack developer; adjust for team size.

---

## Phase 0 — Foundations & scaffolding _(≈ 2–3 days)_
**Goal:** repo skeleton runs locally with empty front + back talking to each other.

- [ ] Create monorepo layout (`frontend/`, `backend/`, `infra/`) — see [Architecture §5](./01-architecture.md).
- [ ] `infra/docker-compose.yml`: Postgres 16 (+pgvector image), Redis 7.
- [ ] Backend: FastAPI app, `/health`, config via `pydantic-settings`, CORS.
- [ ] Frontend: Next.js 15 + Tailwind + shadcn/ui init; a page that calls `/health`.
- [ ] `.env.example`, README, pre-commit (Ruff/Black, ESLint/Prettier).
- [ ] CI: lint + type-check on PR.

**Done when:** `docker compose up` brings up DB+Redis; backend `/health` is green; frontend shows backend status.

---

## Phase 1 — Database & auth _(≈ 3–5 days)_
**Goal:** users can register, log in, and stay logged in.

- [ ] SQLAlchemy models: `users`, `refresh_tokens`, `user_settings` (+ extensions migration enabling `vector`).
- [ ] Alembic baseline migration.
- [ ] Auth service: argon2 hashing, JWT issue/verify, refresh rotation, httpOnly cookies.
- [ ] Endpoints: `/auth/register|login|logout|refresh|me`.
- [ ] Frontend: register/login pages (react-hook-form + Zod), auth provider, protected `(app)` layout, `/auth/refresh`-on-401 logic.

**Done when:** a new user can sign up, log in, refresh silently, and reach an empty dashboard; logout works.

---

## Phase 2 — Nodes & edges CRUD _(≈ 4–6 days)_
**Goal:** the core knowledge-graph data, per user.

- [ ] Models + migrations: `nodes` (with `search_tsv` trigger), `edges`.
- [ ] Repositories + services + Pydantic schemas.
- [ ] Endpoints: nodes CRUD, edges CRUD, `/graph`.
- [ ] Frontend: `/nodes` list + create/edit dialog, `/nodes/[id]` detail with edges, `NodeCard`/`NodeBadge` (type→icon/color), optimistic mutations.
- [ ] "Load sample knowledge base" seeding (port the prototype's 8 demo nodes + links).

**Done when:** user can create/edit/delete nodes, connect them, and see them listed — all scoped to their account.

---

## Phase 3 — Search (lexical → hybrid base) _(≈ 2–3 days)_
**Goal:** real search replacing `LIKE`.

- [ ] Full-text search via `search_tsv` + `ts_rank`.
- [ ] `/search?mode=lexical` endpoint + `/search` page with result cards & highlighting.
- [ ] Filters (type, tag).

**Done when:** keyword search returns ranked results with snippets.

---

## Phase 4 — Embeddings & vector store _(≈ 4–6 days)_
**Goal:** long-term memory foundation.

- [ ] `node_chunks` model + HNSW index.
- [ ] Chunking + Embedding service (Gemini or local sentence-transformers), `EMBEDDING_DIM` config.
- [ ] Background task: embed on node create/update; re-index on edit; backfill command for existing nodes.
- [ ] Semantic search path + **hybrid** fusion (RRF) → upgrade `/search?mode=hybrid` (default).
- [ ] Semantic **suggest-links** → `/nodes/{id}/suggestions`.

**Done when:** semantic & hybrid search work; link suggestions are meaning-based.

---

## Phase 5 — LLM Router + AI features _(≈ 5–7 days)_
**Goal:** Cerebras + Groq + Gemini with fallback, powering summaries/tags.

- [ ] Provider adapters (Cerebras, Groq via OpenAI-compatible; Gemini via google-genai).
- [ ] `LLMRouter` with fallback chain, health checks, retries, timeouts.
- [ ] Redis caching for idempotent AI calls; `usage_events` logging.
- [ ] Endpoints: `/ai/summarize` (stream), `/ai/tags` (structured), `/ai/providers` (health).
- [ ] Frontend: summarize button (streaming), auto-tag in node form, provider status pill on dashboard.

**Done when:** summaries stream in; auto-tagging works; killing one provider transparently fails over to the next.

---

## Phase 6 — RAG chat with memory & citations _(≈ 5–7 days)_
**Goal:** the flagship feature.

- [ ] `chat_threads`, `chat_messages` models + migrations.
- [ ] Retrieval pipeline (embed → vector+lexical → fuse → threshold → assemble) — see [Memory & RAG](./07-memory-and-rag.md).
- [ ] `/chat/stream` SSE endpoint; thread CRUD endpoints.
- [ ] Short-term memory window + rolling summary for long threads.
- [ ] Frontend `/chat`: thread sidebar, streaming messages, citation chips, suggested prompts.

**Done when:** user asks a question, sees a streamed answer grounded in their notes, with clickable citations and remembered context within the thread.

---

## Phase 7 — Dashboard, graph, settings, polish _(≈ 4–6 days)_
**Goal:** the full professional app.

- [ ] `/dashboard`: metric cards, distribution chart, recent nodes, quick actions, AI status.
- [ ] `/graph`: force-directed interactive graph + side filters/connection table.
- [ ] `/settings`: profile, AI provider/model preference, theme, BYOK, export/import, danger zone.
- [ ] Empty states, skeletons, toasts, command palette (⌘K), responsive passes.
- [ ] Retire/deprecate `app.py` once parity reached (keep tagged in git history).

**Done when:** every page in [Frontend Design](./05-frontend-design.md) is implemented and polished.

---

## Phase 8 — Landing page & marketing _(≈ 3–4 days)_
**Goal:** convert visitors.

- [ ] Landing sections (hero, features, how-it-works, providers, demo, FAQ, footer).
- [ ] Pricing, about, legal pages; SEO metadata, OG images, sitemap, analytics.

**Done when:** the public site looks professional and explains the product clearly.

---

## Phase 9 — Hardening, testing, deployment _(≈ 4–6 days)_
**Goal:** production-ready.

- [ ] Rate limiting, input validation review, security headers, CSRF — see [Security](./12-security.md).
- [ ] Tests: pytest (API), Vitest (components), Playwright (critical e2e flows).
- [ ] Observability: Sentry, structured logs, `/metrics`, health checks.
- [ ] Production Docker images; CI/CD deploy pipeline; DB backups; staging env.
- [ ] Load-test the AI path; tune token budgets and fallbacks.

**Done when:** the app is deployed, monitored, backed up, and tested. See [Deployment](./11-deployment.md).

---

## Milestones (vertical slices)

| Milestone | Phases | Outcome |
|-----------|--------|---------|
| **M1 — Auth shell** | 0–1 | Login works, empty dashboard |
| **M2 — Knowledge base** | 2–3 | CRUD + search, single-user value |
| **M3 — Intelligent** | 4–5 | Semantic search + AI summaries/tags with multi-provider |
| **M4 — Conversational** | 6 | RAG chat with memory + citations |
| **M5 — Product** | 7–8 | Full dashboard + landing |
| **M6 — Launch** | 9 | Deployed, tested, monitored |

**Rough total:** ~6–9 weeks solo; faster with a small team working in parallel (frontend vs backend/AI).

---

## Sequencing notes
- Backend value (Phases 1–6) can lead; frontend follows each backend slice.
- Build the **LLM Router early enough** (Phase 5) that RAG (Phase 6) can rely on it.
- Embeddings (Phase 4) must land before RAG (Phase 6).
- Keep the prototype (`app.py`) runnable until Phase 7 for behavior reference.

---

Next: **[10 — Setup Guide](./10-setup-guide.md)**
