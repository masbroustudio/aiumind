# 08 — Skills Matrix

> The "skill" deliverable: the knowledge and capabilities required to build and run NexusMind, mapped to project areas, with learning resources and suggested roles.

---

## 1. Skills by area

### Frontend
| Skill | Level | Why it's needed |
|-------|-------|-----------------|
| TypeScript | ●●●● | Type-safe UI across a large app |
| React 19 (hooks, server/client components) | ●●●● | Core UI |
| Next.js 15 App Router (routing, SSG/ISR, route handlers) | ●●●● | Pages, SEO, app shell |
| Tailwind CSS v4 + design tokens | ●●● | Styling, theming the "metallic" brand |
| shadcn/ui + Radix | ●●● | Accessible component system |
| TanStack Query | ●●● | Server-state, caching, optimistic updates |
| Zustand | ●● | UI state |
| react-hook-form + Zod | ●●● | Forms & validation |
| Data viz (react-force-graph, Recharts) | ●●● | Knowledge graph + dashboard charts |
| SSE / streaming consumption | ●●● | Live AI responses |
| Framer Motion | ●● | Premium feel, transitions |

### Backend
| Skill | Level | Why |
|-------|-------|-----|
| Python 3.12 (async/await) | ●●●● | Core backend |
| FastAPI | ●●●● | REST + SSE API |
| Pydantic v2 | ●●● | Validation, settings |
| SQLAlchemy 2.0 async + Alembic | ●●●● | ORM + migrations |
| PostgreSQL + SQL | ●●●● | Data modeling, indexes, full-text |
| pgvector / vector search | ●●● | Embeddings & semantic search |
| Redis | ●●● | Cache, rate limit, sessions, queues |
| Auth (JWT, argon2, OAuth) | ●●●● | Secure accounts |
| Background tasks / job queues | ●● | Embedding generation |

### AI / ML
| Skill | Level | Why |
|-------|-------|-----|
| LLM API integration (OpenAI-compatible + Gemini SDK) | ●●●● | Cerebras, Groq, Gemini |
| Prompt engineering | ●●● | Summaries, tags, RAG quality |
| RAG architecture | ●●●● | Retrieval, context assembly, citations |
| Embeddings & chunking | ●●● | Long-term memory |
| Streaming generation | ●●● | UX |
| Eval & guardrails | ●● | Answer quality, anti-hallucination |

### DevOps / Platform
| Skill | Level | Why |
|-------|-------|-----|
| Docker & Docker Compose | ●●●● | Local + prod packaging |
| CI/CD (GitHub Actions) | ●●● | Automated test/build/deploy |
| Cloud hosting (Vercel + Render/Railway/Fly/Neon/Upstash) **or** VPS + reverse proxy | ●●● | Deployment |
| Secrets management | ●●● | API keys, JWT secret |
| Observability (Sentry, OpenTelemetry, logs) | ●● | Reliability |
| Backups & migrations in prod | ●● | Data safety |

### Product / Design / QA
| Skill | Level | Why |
|-------|-------|-----|
| UX & visual design (dark, modern) | ●●● | Professional landing + app |
| Accessibility (WCAG AA) | ●● | Inclusive, quality bar |
| Testing (Vitest, Playwright, pytest) | ●●● | Confidence to ship |
| Technical writing | ●● | Docs like this set |

> Levels: ●=aware, ●●=working, ●●●=proficient, ●●●●=strong/owns the area.

---

## 2. Suggested team / role mapping

For a **solo developer**: prioritize FastAPI + Postgres/pgvector + the LLM Router first (backend value), then the Next.js app, then polish. Use shadcn/ui and managed hosting to move fast.

For a **small team**:
| Role | Owns |
|------|------|
| Full-stack / Frontend | Next.js app, design system, graph & chat UI |
| Backend / AI engineer | FastAPI, DB, LLM Router, RAG, embeddings |
| DevOps (part-time) | Docker, CI/CD, hosting, monitoring, backups |
| Designer (part-time) | Brand, landing, UX flows |

---

## 3. Learning resources (official docs first)

- **Next.js** — official docs & "Learn" course (nextjs.org).
- **Tailwind CSS v4** — tailwindcss.com docs.
- **shadcn/ui** — ui.shadcn.com.
- **TanStack Query** — tanstack.com/query.
- **FastAPI** — fastapi.tiangolo.com (incl. async, dependencies, security tutorials).
- **SQLAlchemy 2.0** — docs.sqlalchemy.org (async ORM).
- **pgvector** — github.com/pgvector/pgvector (README + indexing guide).
- **Cerebras Inference** — inference-docs.cerebras.ai.
- **Groq** — console.groq.com/docs (models, OpenAI compatibility, tool use).
- **Gemini API** — ai.google.dev/gemini-api/docs (google-genai SDK, embeddings).
- **RAG concepts** — provider RAG guides + the "Retrieval-Augmented Generation" literature.

> Content above is paraphrased guidance pointing to official sources; verify model names/versions in each provider's console before pinning.

---

## 4. Definition of "ready to build"

A contributor is ready when they can:
1. Run the stack locally via Docker Compose ([Setup Guide](./10-setup-guide.md)).
2. Add a FastAPI endpoint with a Pydantic schema + SQLAlchemy query + test.
3. Add a Next.js page/component wired to the typed API client.
4. Add a provider/model to the LLM Router and see fallback work.
5. Write/run an Alembic migration.

---

Next: **[09 — Roadmap](./09-roadmap.md)**
