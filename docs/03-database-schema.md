# 03 — Database Schema

> PostgreSQL 16 + pgvector. Evolves the prototype's two SQLite tables (`nodes`, `edges`) into a multi-user, AI-ready relational + vector schema.

---

## 1. From prototype to production

The Streamlit prototype used SQLite with:
- `nodes(id, title, content, node_type, tags, created_at, updated_at)`
- `edges(id, source_id, target_id, relation, created_at)`

Production adds: **users** (ownership & isolation), **node_chunks** (vector embeddings for RAG), **chat threads/messages** (conversation memory), **tags** as first-class (optional), and **audit/usage** tracking.

---

## 2. Entity-Relationship Diagram (ERD)

```
┌──────────────┐         ┌───────────────┐         ┌──────────────┐
│    users     │ 1     * │     nodes     │ 1     * │ node_chunks  │
│──────────────│────────▶│───────────────│────────▶│──────────────│
│ id (uuid)PK  │         │ id (uuid) PK  │         │ id PK        │
│ email UNIQUE │         │ user_id FK    │         │ node_id FK   │
│ password_hash│         │ title         │         │ chunk_index  │
│ name         │         │ content       │         │ content      │
│ avatar_url   │         │ node_type     │         │ embedding    │
│ role         │         │ tags[]        │         │   vector(N)  │
│ created_at   │         │ search_tsv    │         │ token_count  │
└──────┬───────┘         │ created_at    │         └──────────────┘
       │                 │ updated_at    │
       │ 1               └───────┬───────┘
       │                         │ source/target
       │ *                       │ *
┌──────▼───────┐         ┌───────▼───────┐
│ chat_threads │ 1     * │     edges     │
│──────────────│────────▶│───────────────│
│ id PK        │         │ id PK         │
│ user_id FK   │         │ user_id FK    │
│ title        │         │ source_id FK  │
│ created_at   │         │ target_id FK  │
└──────┬───────┘         │ relation      │
       │ 1               │ created_at    │
       │ *               └───────────────┘
┌──────▼────────┐
│ chat_messages │
│───────────────│
│ id PK         │
│ thread_id FK  │
│ role          │  (user | assistant | system)
│ content       │
│ provider      │  (cerebras|groq|gemini)
│ model         │
│ cited_node_ids[]
│ tokens_in/out │
│ created_at    │
└───────────────┘
```

Plus supporting tables: `refresh_tokens`, `usage_events`, `user_settings`.

---

## 3. Table definitions (DDL)

> Illustrative SQL. In practice these are SQLAlchemy models managed by Alembic migrations.

### Extensions
```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS vector;     -- pgvector
CREATE EXTENSION IF NOT EXISTS pg_trgm;    -- fuzzy text search (optional)
```

### users
```sql
CREATE TABLE users (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email         CITEXT UNIQUE NOT NULL,
    password_hash TEXT,                       -- null if OAuth-only
    name          TEXT,
    avatar_url    TEXT,
    role          TEXT NOT NULL DEFAULT 'user',  -- user | admin
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    is_verified   BOOLEAN NOT NULL DEFAULT FALSE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### nodes
```sql
CREATE TABLE nodes (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title       TEXT NOT NULL,
    content     TEXT NOT NULL DEFAULT '',
    node_type   TEXT NOT NULL DEFAULT 'note',   -- note|idea|research|meeting|code|article|book|person
    tags        TEXT[] NOT NULL DEFAULT '{}',
    search_tsv  TSVECTOR,                        -- maintained by trigger
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_nodes_user      ON nodes(user_id);
CREATE INDEX idx_nodes_type      ON nodes(user_id, node_type);
CREATE INDEX idx_nodes_tags      ON nodes USING GIN(tags);
CREATE INDEX idx_nodes_search    ON nodes USING GIN(search_tsv);
```

`search_tsv` is kept up to date via a trigger:
```sql
CREATE FUNCTION nodes_tsv_update() RETURNS trigger AS $$
BEGIN
  NEW.search_tsv :=
    setweight(to_tsvector('english', coalesce(NEW.title,'')),   'A') ||
    setweight(to_tsvector('english', coalesce(NEW.content,'')), 'B') ||
    setweight(to_tsvector('english', array_to_string(NEW.tags,' ')), 'C');
  RETURN NEW;
END $$ LANGUAGE plpgsql;

CREATE TRIGGER trg_nodes_tsv BEFORE INSERT OR UPDATE ON nodes
  FOR EACH ROW EXECUTE FUNCTION nodes_tsv_update();
```

### edges
```sql
CREATE TABLE edges (
    id         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    source_id  UUID NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
    target_id  UUID NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
    relation   TEXT NOT NULL DEFAULT 'related',  -- related|references|cites|uses|inspired_by|...
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT no_self_loop CHECK (source_id <> target_id),
    CONSTRAINT uniq_edge UNIQUE (source_id, target_id, relation)
);
CREATE INDEX idx_edges_user   ON edges(user_id);
CREATE INDEX idx_edges_source ON edges(source_id);
CREATE INDEX idx_edges_target ON edges(target_id);
```

### node_chunks (vector store for RAG)
```sql
CREATE TABLE node_chunks (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    node_id     UUID NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    chunk_index INT  NOT NULL DEFAULT 0,
    content     TEXT NOT NULL,
    embedding   VECTOR(768),     -- dimension MUST match the embedding model
    token_count INT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
-- Approximate nearest-neighbour index (cosine distance)
CREATE INDEX idx_chunks_embedding ON node_chunks
    USING hnsw (embedding vector_cosine_ops);
CREATE INDEX idx_chunks_user ON node_chunks(user_id);
```

> **Dimension note:** `VECTOR(768)` assumes a 768-dim model (e.g., many sentence-transformers / Gemini `text-embedding-004`). If you switch models, change the dimension and re-embed. Keep it in one config constant.

### chat_threads & chat_messages (conversation memory)
```sql
CREATE TABLE chat_threads (
    id         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title      TEXT NOT NULL DEFAULT 'New chat',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE chat_messages (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    thread_id     UUID NOT NULL REFERENCES chat_threads(id) ON DELETE CASCADE,
    role          TEXT NOT NULL,           -- user | assistant | system
    content       TEXT NOT NULL,
    provider      TEXT,                    -- cerebras | groq | gemini
    model         TEXT,
    cited_node_ids UUID[] DEFAULT '{}',
    tokens_in     INT,
    tokens_out    INT,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_msgs_thread ON chat_messages(thread_id, created_at);
```

### refresh_tokens (rotation & revocation)
```sql
CREATE TABLE refresh_tokens (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash  TEXT NOT NULL,            -- store hash, never the raw token
    expires_at  TIMESTAMPTZ NOT NULL,
    revoked_at  TIMESTAMPTZ,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_refresh_user ON refresh_tokens(user_id);
```

### user_settings & usage_events
```sql
CREATE TABLE user_settings (
    user_id            UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    preferred_provider TEXT DEFAULT 'auto',   -- auto | cerebras | groq | gemini
    preferred_model    TEXT,
    theme              TEXT DEFAULT 'dark',
    byok_encrypted     JSONB,                 -- optional user-provided keys, encrypted
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE usage_events (
    id         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id    UUID REFERENCES users(id) ON DELETE SET NULL,
    kind       TEXT NOT NULL,           -- chat | summarize | tag | embed
    provider   TEXT,
    model      TEXT,
    tokens_in  INT,
    tokens_out INT,
    latency_ms INT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_usage_user_time ON usage_events(user_id, created_at);
```

---

## 4. Hybrid search (the upgrade over `LIKE`)

The prototype's `search_nodes` used `LIKE '%q%'`. Production uses **hybrid search**:

1. **Lexical**: rank by `search_tsv @@ websearch_to_tsquery(:q)` using `ts_rank`.
2. **Semantic**: embed the query, find nearest `node_chunks` by cosine distance.
3. **Fuse**: combine with weighted scores (e.g., Reciprocal Rank Fusion) and return de-duplicated nodes.

```sql
-- Semantic part (top-k chunks for a user)
SELECT node_id, 1 - (embedding <=> :query_vec) AS score
FROM node_chunks
WHERE user_id = :uid
ORDER BY embedding <=> :query_vec
LIMIT 20;
```

See [Memory & RAG](./07-memory-and-rag.md) for the full retrieval pipeline.

---

## 5. Migrations (Alembic)

- Every schema change is a versioned Alembic migration in `backend/alembic/versions/`.
- The first migration enables extensions and creates all tables.
- Run on deploy: `alembic upgrade head` (wired into the backend container start or CI step).
- Never edit a shipped migration; add a new one.

---

## 6. Data lifecycle & integrity

- **Ownership:** every domain row has `user_id`; all queries filter by the authenticated user (defense-in-depth against horizontal access).
- **Cascades:** deleting a user/node cascades to edges, chunks, messages.
- **Re-embedding:** updating a node's content re-chunks and re-embeds (background task), replacing old chunks.
- **Backups:** automated daily Postgres snapshots + point-in-time recovery where supported; export endpoint for user-level data portability.
- **Soft delete (optional):** add `deleted_at` if you need a trash/restore UX.

---

Next: **[04 — API Design](./04-api-design.md)**
