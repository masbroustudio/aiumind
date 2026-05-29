# aiumind

> Full-stack AI-powered knowledge management app. Connect ideas. Discover insights.

A modern web application that turns scattered knowledge into a connected, searchable, AI-augmented second brain. Built with FastAPI, Next.js, PostgreSQL + pgvector, and multi-provider AI (Cerebras, Groq, Gemini).

## Project Structure

```
aiumind/
├── frontend/          # Next.js 15 + Tailwind CSS v4 + shadcn/ui
├── backend/           # FastAPI + Pydantic + SQLAlchemy
├── infra/             # Docker Compose (Postgres + Redis)
├── docs/              # Architecture & planning documentation
├── .github/workflows/ # CI/CD pipelines
└── .env.example       # Environment variable reference
```

## Prerequisites

- **Node.js** 22+ and **pnpm** 9+
- **Python** 3.11+ and **uv**
- **Docker** + Docker Compose (for database and Redis)

## Quick Start

### 1. Environment

```bash
cp .env.example .env
# Edit .env with your settings (at minimum, AI provider keys are optional for Phase 0)
```

### 2. Infrastructure (Postgres + Redis)

```bash
docker compose -f infra/docker-compose.yml up -d
```

### 3. Backend

```bash
cd backend
uv venv --python 3.11
source .venv/bin/activate
uv pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

Backend API docs: http://localhost:8000/docs
Health check: http://localhost:8000/health

### 4. Frontend

```bash
cd frontend
pnpm install
pnpm dev
```

Frontend: http://localhost:3000

## Development Commands

### Backend

```bash
cd backend
ruff check .              # Lint
ruff format .             # Format
pyright                   # Type check
pytest tests/ -v          # Run tests
```

### Frontend

```bash
cd frontend
pnpm lint                 # Lint (ESLint)
pnpm exec tsc --noEmit   # Type check
pnpm build                # Production build
pnpm dev                  # Dev server
```

## Documentation

See the [docs/](./docs/) folder for full architecture, API design, tech stack decisions, and deployment guides.

## License

Private - All rights reserved.
