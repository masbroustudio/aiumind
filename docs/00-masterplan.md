# 00 — Masterplan & Blueprint

> The "why", "what", and "how big" of NexusMind. Start here.

---

## 1. Vision

> **Turn scattered knowledge into a connected, searchable, AI-augmented second brain.**

NexusMind lets a person or team capture everything they learn — notes, ideas, research, meetings, code, articles, books, people — as a **graph of connected ideas**, and then use fast LLMs to summarize, link, and answer questions over that graph.

The prototype already proves the concept in Streamlit. This masterplan turns it into a product people can sign up for, trust with their data, and use daily.

---

## 2. Product pillars

1. **Capture without friction** — create a node in seconds; AI suggests tags and links.
2. **Connections are first-class** — typed edges (`cites`, `references`, `inspired_by`, ...) build a real knowledge graph.
3. **See the whole picture** — an interactive, zoomable graph and a metrics dashboard.
4. **Ask your knowledge** — RAG chat answers strictly from your own nodes, with citations.
5. **Fast & multi-model AI** — Cerebras and Groq for sub-second responses; Gemini for deep reasoning and long context.
6. **Professional, modern, trustworthy** — polished UI, real auth, real database, real deployment.

---

## 3. Goals & non-goals

### Goals (v1.0)
- Public **landing page** that explains the product and converts visitors.
- **Authentication**: email/password register & login, sessions, password reset, optional Google OAuth.
- **Dashboard** with: overview metrics, node CRUD, typed connections, interactive graph, AI tools, hybrid search, settings.
- **AI features** ported & upgraded from the prototype: summarize, auto-tag, suggest links, **RAG chat with citations**, all backed by Cerebras/Groq/Gemini with automatic fallback.
- **Per-user data isolation** — every node/edge belongs to a user (and later, a workspace).
- **Production deployment** with CI/CD, monitoring, and backups.

### Non-goals (v1.0 — deferred)
- Real-time multiplayer collaboration (CRDT) — planned for v2.
- Mobile native apps — responsive web first.
- Marketplace / public knowledge sharing.
- Fine-tuning custom models — we use hosted inference only.
- Billing/subscriptions — design for it, but ship free tier first.

---

## 4. Target users (personas)

| Persona | Need | Key features |
|---------|------|--------------|
| **Researcher / PhD** | Link papers, concepts, and notes; ask "what did I read about X?" | Nodes (`research`, `article`), graph, RAG chat |
| **Software engineer** | Keep snippets, decisions, and docs connected | `code` nodes, search, auto-tag |
| **Product manager** | Meeting notes, decisions, people, roadmaps | `meeting`, `person`, dashboard metrics |
| **Lifelong learner** | Books, ideas, a personal "second brain" | `book`, `idea`, suggested links |
| **Small team (v1.5)** | Shared knowledge base | Workspaces, roles, shared graph |

---

## 5. Scope map (feature inventory)

Ported from the prototype, then expanded. See [Frontend Design](./05-frontend-design.md) and [API Design](./04-api-design.md) for detail.

### Already in prototype → keep & upgrade
- Node types: `note, idea, research, meeting, code, article, book, person`
- Typed edges/relations between nodes
- Dashboard metrics (total nodes, connections, avg links, distribution donut)
- Interactive knowledge graph (Plotly → upgrade to force-directed web graph)
- AI: summarize, auto-tag, RAG Q&A
- Keyword link suggestions, keyword search
- Seed/demo data + clear-all

### New in full-stack v1
- Landing page + marketing sections
- Auth (register, login, logout, refresh, reset, OAuth-ready)
- Per-user accounts & data isolation
- **Vector (semantic) search** + **hybrid search** replacing `LIKE`
- **Streaming AI responses** (token-by-token via SSE)
- **Citations** in RAG answers (which nodes were used)
- **Conversation memory** for the AI chat (threads, history)
- Multi-provider AI with health checks & automatic fallback
- Settings: profile, AI provider preference, API keys (BYOK optional), theme
- Import/export (JSON, Markdown), bulk operations
- Activity feed / recent changes
- Rate limiting, audit logging, observability

---

## 6. The "skill, memory, steps" the brief asked for — where they live

The original brief asked for *masterplan/blueprint, **skill**, **memory**, **langkah-langkah (steps)**, setup manual hingga deployment*. Here is the map:

| Requested item | Where it is documented |
|----------------|------------------------|
| **Masterplan / blueprint** | This file + [Architecture](./01-architecture.md) |
| **Skill** (skills & knowledge needed) | [08 — Skills Matrix](./08-skills.md) |
| **Memory** (AI memory architecture) | [07 — Memory & RAG](./07-memory-and-rag.md) |
| **Langkah-langkah** (step-by-step) | [09 — Roadmap](./09-roadmap.md) |
| **Setup manual** | [10 — Setup Guide](./10-setup-guide.md) |
| **Deployment** | [11 — Deployment](./11-deployment.md) |

---

## 7. High-level architecture (one paragraph)

A **Next.js** frontend (landing + app) talks over HTTPS to a **FastAPI** backend. FastAPI persists data in **PostgreSQL** (with the **pgvector** extension for embeddings) and uses **Redis** for caching, sessions, and rate limiting. An **LLM Router** service inside the backend abstracts **Cerebras**, **Groq**, and **Gemini** behind one interface, with health checks and automatic fallback, and streams tokens back to the browser via **Server-Sent Events**. Full diagram in [Architecture](./01-architecture.md).

```
Browser ─▶ Next.js (Vercel) ─▶ FastAPI (REST + SSE) ─▶ PostgreSQL + pgvector
                                      │                └─ Redis (cache/sessions)
                                      └─ LLM Router ─▶ Cerebras / Groq / Gemini
```

---

## 8. Success metrics

| Category | Metric | v1 target |
|----------|--------|-----------|
| Activation | % of signups that create ≥3 nodes | > 50% |
| Engagement | Weekly active users / signups | > 30% |
| AI quality | RAG answers rated "helpful" | > 70% |
| Performance | First AI token (p95) | < 1.5s (Cerebras/Groq) |
| Performance | Dashboard load (p95) | < 2s |
| Reliability | API uptime | > 99.5% |
| AI resilience | Requests served despite a provider outage | ~100% (via fallback) |

---

## 9. Risks & mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| LLM provider outage / rate limits | AI features fail | Multi-provider **router with fallback** + Redis caching of results |
| API keys leaked | Cost & data risk | Server-side only, secret manager, rotation, never in frontend |
| Cost runaway on inference | Budget | Token caps, per-user rate limits, prefer cheap/fast models first |
| Vector search returns irrelevant context | Bad answers | Hybrid search + reranking + min-similarity threshold + citations |
| Scope creep | Slipped timeline | Strict v1 scope (this doc) + phased [Roadmap](./09-roadmap.md) |
| Data loss | Trust | Automated Postgres backups + export feature |

---

## 10. Guiding principles

1. **Server owns secrets.** No AI API key ever reaches the browser (unless user opts into BYOK, stored encrypted).
2. **Degrade gracefully.** Every AI call has a fallback; the app stays usable if AI is down.
3. **Type everything.** TypeScript on the front, Pydantic on the back, typed DB models.
4. **Stream by default.** AI responses stream so the UI feels instant.
5. **Cite the source.** RAG answers reference the nodes they used.
6. **Ship vertically.** Each phase delivers an end-to-end usable slice, not a half-built layer.

---

Next: **[01 — Architecture](./01-architecture.md)**
