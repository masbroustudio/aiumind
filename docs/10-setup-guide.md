# 10 — Setup Guide (Manual, Local)

> The "setup manual" deliverable. Get the full stack running on your machine from zero. Two paths: **Docker Compose (recommended)** and **fully manual**.

---

## 1. Prerequisites

| Tool | Version | Check |
|------|---------|-------|
| Git | any recent | `git --version` |
| Docker + Docker Compose | latest | `docker --version && docker compose version` |
| Node.js | 20+ (22 recommended) | `node -v` |
| pnpm | 9+ | `pnpm -v` (or `npm i -g pnpm`) |
| Python | 3.12 | `python --version` |
| uv (or pip) | latest | `uv --version` |

**API keys you'll want** (free tiers exist for all three):
- `CEREBRAS_API_KEY` — Cerebras Cloud console
- `GROQ_API_KEY` — Groq Cloud console
- `GEMINI_API_KEY` — Google AI Studio

You can start with **just one** provider; the router uses whatever is configured.

---

## 2. Get the code

```bash
git clone https://github.com/masbroustudio/aiumind.git
cd aiumind
```

> The current repo contains the legacy Streamlit app (`app.py`) and these docs. As you implement the [Roadmap](./09-roadmap.md), you'll add `frontend/`, `backend/`, and `infra/`. The commands below describe the **target** layout.

---

## 3. Environment variables

```bash
cp .env.example .env
# edit .env and fill in secrets (DB url, JWT secret, AI keys)
```

See the full list in [Environment Reference](./13-env-reference.md). Minimum to boot:

```env
# Database & cache
DATABASE_URL=postgresql+asyncpg://nexus:nexus@localhost:5432/nexusmind
REDIS_URL=redis://localhost:6379/0

# Auth
JWT_SECRET=change-me-to-a-long-random-string
ACCESS_TOKEN_TTL_MIN=15
REFRESH_TOKEN_TTL_DAYS=14

# AI (at least one)
AI_PROVIDER_ORDER=cerebras,groq,gemini
CEREBRAS_API_KEY=...
GROQ_API_KEY=...
GEMINI_API_KEY=...

# Embeddings
EMBEDDING_PROVIDER=local           # local = no API needed to start
EMBEDDING_MODEL=all-MiniLM-L6-v2
EMBEDDING_DIM=384

# Frontend
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```

> Tip: `EMBEDDING_PROVIDER=local` lets you develop RAG without an embeddings API key. If you set `EMBEDDING_DIM`, keep it consistent with the `VECTOR(N)` column in migrations.

Generate a strong secret:
```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

---

## 4. Path A — Docker Compose (recommended)

A single command brings up Postgres (pgvector), Redis, backend, and frontend.

```bash
docker compose -f infra/docker-compose.yml up --build
```

Then run migrations (first time / after schema changes):
```bash
docker compose -f infra/docker-compose.yml exec backend alembic upgrade head
```

Open:
- Frontend: http://localhost:3000
- Backend docs (Swagger): http://localhost:8000/docs
- Health: http://localhost:8000/health

Stop:
```bash
docker compose -f infra/docker-compose.yml down        # keep data
docker compose -f infra/docker-compose.yml down -v      # wipe volumes (fresh DB)
```

### Example `infra/docker-compose.yml` (reference)
```yaml
services:
  db:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_USER: nexus
      POSTGRES_PASSWORD: nexus
      POSTGRES_DB: nexusmind
    ports: ["5432:5432"]
    volumes: ["pgdata:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U nexus"]
      interval: 5s
      retries: 10

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  backend:
    build: ../backend
    env_file: ../.env
    depends_on:
      db: { condition: service_healthy }
      redis: { condition: service_started }
    ports: ["8000:8000"]
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build: ../frontend
    env_file: ../.env
    depends_on: [backend]
    ports: ["3000:3000"]
    command: pnpm dev

volumes:
  pgdata:
```

---

## 5. Path B — Fully manual (no Docker for the apps)

### 5.1 Start Postgres + Redis
Easiest is still Docker for just the infra:
```bash
docker run -d --name nexus-db -e POSTGRES_USER=nexus -e POSTGRES_PASSWORD=nexus \
  -e POSTGRES_DB=nexusmind -p 5432:5432 pgvector/pgvector:pg16
docker run -d --name nexus-redis -p 6379:6379 redis:7-alpine
```
(Or install Postgres 16 + the `vector` extension and Redis natively.)

### 5.2 Backend
```bash
cd backend
uv venv && source .venv/bin/activate        # or: python -m venv .venv && source .venv/bin/activate
uv pip install -e .                          # or: pip install -r requirements.txt
alembic upgrade head                         # create tables
uvicorn app.main:app --reload --port 8000
```
Backend at http://localhost:8000 — verify `GET /health`.

### 5.3 Frontend
```bash
cd frontend
pnpm install
pnpm dev
```
Frontend at http://localhost:3000.

### 5.4 Backfill embeddings (after adding nodes)
```bash
cd backend
python -m app.scripts.backfill_embeddings   # embeds any nodes missing chunks
```

---

## 6. First run checklist

1. `GET http://localhost:8000/health` → all green (DB, Redis, providers).
2. Register a user at `/register`.
3. Click **"Load sample knowledge base"** to seed demo nodes (ported from the prototype).
4. Try **search** (keyword + semantic), **summarize** a node, and **AI chat**.
5. Open **`/graph`** to see the force-directed visualization.

---

## 7. Common issues

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `extension "vector" does not exist` | Plain Postgres image | Use `pgvector/pgvector:pg16` or `CREATE EXTENSION vector;` |
| Vector dim mismatch error | `EMBEDDING_DIM` ≠ column / model | Align `EMBEDDING_DIM`, model, and `VECTOR(N)`; re-embed |
| 401 loops on the app | Cookie/CORS/secret misconfig | Same site/domain, set `JWT_SECRET`, allow credentials in CORS |
| AI calls all fail | No/invalid keys | Set at least one provider key; check `/ai/providers` |
| Frontend can't reach API | Wrong base URL | Set `NEXT_PUBLIC_API_BASE_URL` |
| Migrations not applied | Forgot `alembic upgrade head` | Run it (or via compose exec) |

---

## 8. Useful dev commands

```bash
# Backend
alembic revision --autogenerate -m "add chat tables"
alembic upgrade head
pytest
ruff check . && black .

# Frontend
pnpm dev
pnpm build
pnpm lint
pnpm test            # vitest
pnpm exec playwright test
pnpm gen:api         # regenerate typed client from backend OpenAPI
```

---

## 9. Running the legacy prototype (optional reference)

The original Streamlit app still runs for behavior comparison:
```bash
pip install -r requirements.txt
streamlit run app.py
```

---

Next: **[11 — Deployment](./11-deployment.md)**
