# 07 — Memory & RAG

> How NexusMind remembers and retrieves. Covers embeddings, the vector store, the retrieval pipeline, and the layered "memory" model for the AI.

The prototype's `ai_qa()` stuffed **all** nodes into the prompt — fine for 8 demo nodes, impossible at scale. Production replaces this with proper **retrieval-augmented generation (RAG)** plus a **memory** architecture.

---

## 1. Memory model (three layers)

| Layer | What it is | Where it lives | Lifetime |
|-------|-----------|----------------|----------|
| **Working memory** | The current request's prompt: system + retrieved context + recent turns + question | In-process, per request | One call |
| **Short-term memory** | Recent messages in the active chat thread | `chat_messages` (Postgres) | Per thread |
| **Long-term memory** | The user's entire knowledge base, embedded for semantic recall | `node_chunks` vectors (pgvector) | Persistent |

This is the "memory" the brief asked for: the app **remembers the conversation** (short-term) and can **recall anything the user ever stored** (long-term via vectors), assembling both into **working memory** for each answer.

```
            ┌──────────────── WORKING MEMORY (this request) ─────────────────┐
            │ system prompt + retrieved chunks + recent turns + new question  │
            └───────▲───────────────────────▲──────────────────────▲─────────┘
                    │                        │                      │
        long-term (pgvector)        short-term (thread)        user input
        top-k node_chunks           last N messages            question
```

---

## 2. Embeddings

### Pipeline (on node create/update)
```
node.content
  └─▶ chunk (e.g. 500–800 tokens, ~15% overlap)
        └─▶ embed each chunk (Gemini text-embedding-004 OR local sentence-transformers)
              └─▶ store in node_chunks(embedding VECTOR(EMBEDDING_DIM), content, node_id, user_id)
```

- Runs as a **background task** so node creation stays instant.
- On update, **delete old chunks → re-chunk → re-embed** (idempotent re-index).
- **Dimension consistency is critical**: `EMBEDDING_DIM` must match the model and the `VECTOR(N)` column. Changing models = full re-embed migration.

### Provider choice
| Option | Pros | Cons |
|--------|------|------|
| **Gemini embeddings** | High quality, hosted, no local compute | Cost, network dependency |
| **Local sentence-transformers** | Free, offline, fast for small scale | Needs CPU/RAM, model download |

Configurable via `EMBEDDING_PROVIDER`. Default: Gemini for quality; switch to local for cost/offline.

---

## 3. Retrieval pipeline (RAG)

```
1. User asks a question in a thread.
2. Embed the question → query_vec.
3. Vector search (user-scoped):
     SELECT node_id, content, 1 - (embedding <=> :query_vec) AS score
     FROM node_chunks WHERE user_id = :uid
     ORDER BY embedding <=> :query_vec LIMIT k;      -- e.g. k=8
4. (Hybrid) Also run lexical search on nodes.search_tsv; fuse rankings (RRF).
5. Filter by min similarity threshold (drop weak matches).
6. (Optional) Rerank top candidates (cross-encoder or LLM rerank) → keep top n (e.g. 4–6).
7. Build context block from selected chunks (include node title + id for citations).
8. Load short-term memory: last N messages of the thread (token-bounded).
9. Compose prompt: RAG_SYSTEM + context + history + question.
10. LLMRouter.stream(...) → answer tokens.
11. Persist: user msg + assistant msg + cited_node_ids + usage.
```

### Context assembly & token budget
- Cap total context tokens (e.g., 3–6k) so we stay fast and cheap on Cerebras/Groq; use Gemini when long context is genuinely needed.
- Each context item carries its **node title + id** so the model can cite and the API can return `cited_node_ids`.
- If retrieval returns nothing above threshold → the assistant says it doesn't have that in the knowledge base (no hallucination).

### Citations
- The answer references node titles; the backend maps used chunks → `node_ids` and returns them via the SSE `citations` event.
- Frontend renders citation chips linking to `/nodes/[id]`.

---

## 4. Hybrid search detail

Lexical (`tsvector`) catches exact terms/keywords; vector catches meaning/synonyms. **Reciprocal Rank Fusion** combines them:

```
score(node) = Σ over rankers  1 / (k_rrf + rank_in_ranker(node))     # k_rrf ≈ 60
```

Return de-duplicated nodes sorted by fused score. This powers both `/search` and the retrieval step of `/chat/stream`.

---

## 5. Suggested links (semantic) — upgrade of `suggest_links()`

The prototype suggested links by counting shared words. Production uses embeddings:

```
For node X:
  take X's chunk embeddings (or a node-level mean embedding)
  find nearest OTHER nodes by cosine similarity (exclude already-linked, exclude self)
  return top 5 with a similarity score and a one-line "why related" (optional LLM)
```

Exposed at `GET /nodes/{id}/suggestions`. The user accepts a suggestion → creates an edge.

---

## 6. Conversation memory management

- **Window:** include the last N turns (e.g., 6–10 messages), token-bounded.
- **Summarization for long threads:** when a thread grows large, periodically summarize older turns into a compact "thread summary" message (cheap model) and keep only the summary + recent turns in working memory. (Sliding window + rolling summary.)
- **Thread isolation:** memory never leaks across threads or users (all queries are `user_id`/`thread_id` scoped).

---

## 7. Quality safeguards

| Risk | Safeguard |
|------|-----------|
| Hallucination | "Answer ONLY from context" system prompt + min-similarity threshold + "say you don't know" |
| Irrelevant context | Hybrid search + reranking + threshold |
| Stale vectors | Re-embed on node update; background re-index job |
| Cross-user leakage | Every vector/lexical query filtered by `user_id` |
| Cost/latency blowup | Token budgets, caching, prefer fast providers, cap k |

---

## 8. Future memory enhancements (post-v1)

- **Entity / semantic memory:** extract entities and store a structured "user profile" the assistant can use.
- **Auto-knowledge-graph:** let the LLM propose edges from content (turn unstructured notes into graph relations automatically).
- **Per-workspace memory** for teams.
- **Dedicated vector DB** (Qdrant/Weaviate) if pgvector hits scale limits.

---

Next: **[08 — Skills Matrix](./08-skills.md)**
