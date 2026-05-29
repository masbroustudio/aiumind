# NexusMind — Full-Stack Modernization Docs

> **Masterplan & blueprint** for evolving the current Streamlit prototype (`app.py`) into a modern, professional, full-stack AI web application.

This `docs/` folder is the single source of truth for the project. It is written so a developer (or an AI coding agent) can pick up any document and start building with full context.

---

## What we are building

**NexusMind** is an **AI-powered Knowledge Graph** workspace. Users capture notes, ideas, research, meetings, code snippets, articles, books, and people as **nodes**, connect them with typed **edges**, visualize the graph, and use AI to **summarize**, **auto-tag**, **suggest links**, and **chat with their knowledge base (RAG)**.

The current implementation is a single-file Streamlit app. This blueprint redesigns it as a true full-stack product:

| Layer | Current (prototype) | Target (this blueprint) |
|-------|---------------------|--------------------------|
| Frontend | Streamlit (server-rendered widgets) | Next.js 15 + React 19 + TypeScript + Tailwind + shadcn/ui |
| Pages | 5 tabs in one app | Landing, Auth (login/register), full Dashboard suite |
| Backend | Inline Python functions | FastAPI (async) REST + SSE, layered architecture |
| Database | SQLite, single file | PostgreSQL 16 + `pgvector`, Redis cache |
| Auth | None | JWT (access + refresh), httpOnly cookies, OAuth-ready |
| AI | Ollama + HuggingFace | **Cerebras + Groq + Gemini** via a provider router with fallback |
| Search | `LIKE` SQL | Hybrid: full-text + vector similarity (RAG) |
| Deploy | `streamlit run` | Docker Compose, Vercel + managed services, or VPS |

---

## How to read these docs

Read in order for a full understanding, or jump to what you need.

| # | Document | What it covers |
|---|----------|----------------|
| 00 | [Masterplan](./00-masterplan.md) | Vision, goals, scope, personas, success metrics, the big picture |
| 01 | [Architecture](./01-architecture.md) | System diagram, components, data flow, repo/monorepo layout |
| 02 | [Tech Stack](./02-tech-stack.md) | Every library/tool chosen and **why** |
| 03 | [Database Schema](./03-database-schema.md) | Tables, relationships, migrations, pgvector, ERD |
| 04 | [API Design](./04-api-design.md) | REST endpoints, payloads, auth flow, SSE streaming |
| 05 | [Frontend Design](./05-frontend-design.md) | Pages, components, design system, routing, state |
| 06 | [AI Integration](./06-ai-integration.md) | Cerebras / Groq / Gemini router, fallback, prompts, streaming |
| 07 | [Memory & RAG](./07-memory-and-rag.md) | Conversation memory, embeddings, retrieval, vector store |
| 08 | [Skills Matrix](./08-skills.md) | Skills/knowledge required, learning resources, team roles |
| 09 | [Roadmap](./09-roadmap.md) | Phased, step-by-step delivery plan with milestones |
| 10 | [Setup Guide](./10-setup-guide.md) | Manual local setup from zero to running |
| 11 | [Deployment](./11-deployment.md) | Docker, cloud, and VPS deployment + CI/CD |
| 12 | [Security & Compliance](./12-security.md) | Authn/z, secrets, OWASP, rate limiting, privacy |
| 13 | [Environment Reference](./13-env-reference.md) | Every environment variable explained |

---

## Quick navigation by role

- **Founder / PM** → [Masterplan](./00-masterplan.md), [Roadmap](./09-roadmap.md)
- **Frontend dev** → [Frontend Design](./05-frontend-design.md), [API Design](./04-api-design.md), [Tech Stack](./02-tech-stack.md)
- **Backend dev** → [Architecture](./01-architecture.md), [API Design](./04-api-design.md), [Database](./03-database-schema.md), [AI Integration](./06-ai-integration.md)
- **AI / ML engineer** → [AI Integration](./06-ai-integration.md), [Memory & RAG](./07-memory-and-rag.md)
- **DevOps** → [Deployment](./11-deployment.md), [Security](./12-security.md), [Environment Reference](./13-env-reference.md)
- **New joiner** → [Skills Matrix](./08-skills.md), then [Setup Guide](./10-setup-guide.md)

---

## Status

This is a **planning artifact**. No application code has been changed by these docs — the existing `app.py` Streamlit prototype remains the reference for product behavior. Implementation should follow the [Roadmap](./09-roadmap.md).

_Last updated: 2026-05-29_
