# 04 — API Design

> FastAPI REST API under `/api/v1`. JSON in, JSON out, SSE for streaming AI. Auto-documented at `/docs` (Swagger) and `/redoc`.

---

## 1. Conventions

- **Base path:** `/api/v1`
- **Auth:** httpOnly cookies (`access_token`, `refresh_token`). Bearer header also supported for non-browser clients.
- **Content type:** `application/json` (except SSE endpoints → `text/event-stream`).
- **IDs:** UUID strings.
- **Timestamps:** ISO-8601 UTC.
- **Pagination:** `?limit=&cursor=` (cursor-based) for lists.
- **Validation:** Pydantic models; invalid input → `422`.

### Standard error envelope
```json
{
  "error": {
    "code": "NODE_NOT_FOUND",
    "message": "Node not found.",
    "request_id": "req_01H...",
    "details": {}
  }
}
```

### Status codes
`200` OK · `201` Created · `204` No Content · `400` Bad Request · `401` Unauthorized · `403` Forbidden · `404` Not Found · `409` Conflict · `422` Validation · `429` Rate Limited · `500` Server Error.

---

## 2. Endpoint map

### Auth — `/api/v1/auth`
| Method | Path | Description |
|--------|------|-------------|
| POST | `/register` | Create account (email, password, name) |
| POST | `/login` | Authenticate, set cookies |
| POST | `/logout` | Revoke refresh token, clear cookies |
| POST | `/refresh` | Rotate access token using refresh cookie |
| GET  | `/me` | Current user profile |
| POST | `/password/forgot` | Send reset email |
| POST | `/password/reset` | Reset password with token |
| GET  | `/oauth/google` | Begin Google OAuth (optional) |
| GET  | `/oauth/google/callback` | OAuth callback |

### Nodes — `/api/v1/nodes`
| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | List nodes (filters: `node_type`, `tag`, `q`, pagination) |
| POST | `/` | Create node (triggers async embedding) |
| GET | `/{id}` | Get one node (with its edges) |
| PATCH | `/{id}` | Update node (re-embeds on content change) |
| DELETE | `/{id}` | Delete node (cascades edges + chunks) |
| GET | `/{id}/suggestions` | AI-suggested links for this node |
| POST | `/bulk` | Bulk import nodes |

### Edges — `/api/v1/edges`
| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | List edges (optionally by `node_id`) |
| POST | `/` | Create edge (source, target, relation) |
| DELETE | `/{id}` | Delete edge |

### Graph — `/api/v1/graph`
| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Nodes + edges shaped for the graph viz (counts, sizes) |

### Search — `/api/v1/search`
| Method | Path | Description |
|--------|------|-------------|
| GET | `/?q=&mode=hybrid` | Hybrid (default) / lexical / semantic search |

### AI — `/api/v1/ai`
| Method | Path | Description |
|--------|------|-------------|
| POST | `/summarize` | Summarize text/node (streamable) |
| POST | `/tags` | Suggest tags for title+content |
| POST | `/suggest-links` | Suggest related nodes (semantic) |
| GET | `/providers` | Provider health + available models |

### Chat (RAG) — `/api/v1/chat`
| Method | Path | Description |
|--------|------|-------------|
| GET | `/threads` | List chat threads |
| POST | `/threads` | Create a thread |
| GET | `/threads/{id}` | Thread + messages |
| DELETE | `/threads/{id}` | Delete thread |
| POST | `/stream` | **SSE** streaming RAG answer |

### Users / Settings — `/api/v1/users`
| Method | Path | Description |
|--------|------|-------------|
| PATCH | `/me` | Update profile |
| GET | `/me/settings` | Get settings |
| PATCH | `/me/settings` | Update settings (provider, theme, BYOK) |
| GET | `/me/export` | Export all data (JSON) |
| GET | `/me/usage` | AI usage stats |

### System
| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness/readiness (DB, Redis, providers) |
| GET | `/metrics` | Prometheus metrics (internal) |

---

## 3. Key payload examples

### Register / Login
```http
POST /api/v1/auth/register
{ "email": "ada@example.com", "password": "S3cure!pass", "name": "Ada" }

201 → { "id": "uuid", "email": "ada@example.com", "name": "Ada" }
       Set-Cookie: access_token=...; HttpOnly; Secure; SameSite=Lax
       Set-Cookie: refresh_token=...; HttpOnly; Secure; SameSite=Lax
```

### Create node
```http
POST /api/v1/nodes
{
  "title": "Attention Is All You Need",
  "content": "The Transformer architecture replaced RNNs with self-attention...",
  "node_type": "article",
  "tags": ["nlp", "transformers"]
}

201 → {
  "id": "uuid", "title": "...", "node_type": "article",
  "tags": ["nlp","transformers"], "created_at": "2026-05-29T..."
}
```

### Hybrid search
```http
GET /api/v1/search?q=what%20is%20self-attention&mode=hybrid&limit=10

200 → {
  "results": [
    { "node": { "id":"uuid", "title":"Attention Is All You Need", "node_type":"article" },
      "score": 0.87, "matched": "semantic+lexical",
      "snippet": "...replaced RNNs with self-attention..." }
  ],
  "mode": "hybrid"
}
```

### AI tag suggestion
```http
POST /api/v1/ai/tags
{ "title": "Docker Development", "content": "multi-stage builds, compose, health checks..." }

200 → { "tags": ["docker","devops","deployment"], "provider": "groq", "model": "llama-3.3-70b-versatile" }
```

---

## 4. Streaming chat (SSE)

The chat endpoint streams tokens so the UI feels instant.

```http
POST /api/v1/chat/stream
Accept: text/event-stream
{ "thread_id": "uuid-or-null", "question": "What ML concepts have I documented?" }
```

Server emits events:
```
event: meta
data: {"thread_id":"uuid","provider":"cerebras","model":"llama-3.3-70b"}

event: token
data: {"delta":"Based on "}

event: token
data: {"delta":"your notes, "}

event: citations
data: {"node_ids":["uuid1","uuid2"]}

event: done
data: {"tokens_in":812,"tokens_out":143,"latency_ms":640}
```

**Frontend** consumes this with `fetch` + a stream reader (or `EventSource` for GET variants), appending `delta`s to the live message and rendering citations when received.

**Pipeline behind `/chat/stream`:**
1. Embed question → vector search user's `node_chunks` (top-k).
2. Load recent thread messages (memory window).
3. Build the RAG prompt (system + context + history + question).
4. `LLMRouter.stream(...)` → Cerebras, fallback Groq, fallback Gemini.
5. Persist messages + `cited_node_ids` + usage on completion.

See [AI Integration](./06-ai-integration.md) and [Memory & RAG](./07-memory-and-rag.md).

---

## 5. Auth & session flow

```
register/login ──▶ issue access (≈15 min) + refresh (≈7–30 days) as httpOnly cookies
   │
   ├─ each request: verify access token signature + expiry
   ├─ on 401 (expired): client calls /auth/refresh ──▶ rotate tokens
   └─ logout: revoke refresh (store hash in refresh_tokens.revoked_at) + clear cookies
```

- Access token: signed JWT, short TTL, carries `sub` (user id), `role`.
- Refresh token: opaque/JWT, long TTL, **rotated** on each use; old token revoked (reuse detection → force re-login).
- CSRF: SameSite cookies + CSRF token for state-changing requests if cookies are cross-site.

Details in [Security](./12-security.md).

---

## 6. Rate limiting

| Scope | Limit (example) |
|-------|-----------------|
| Global per IP | 100 req / min |
| Auth endpoints | 10 req / min / IP |
| AI endpoints (chat/summarize) | 20 req / min / user |
| Embedding (writes) | 60 nodes / min / user |

Enforced via Redis token buckets; `429` returns `Retry-After`.

---

## 7. Versioning & typed client

- Version in the path (`/api/v1`). Breaking changes → `/api/v2`.
- Backend publishes **OpenAPI** at `/openapi.json`.
- Frontend generates a typed client with `openapi-typescript` so UI calls are type-checked against the real API.

---

Next: **[05 — Frontend Design](./05-frontend-design.md)**
