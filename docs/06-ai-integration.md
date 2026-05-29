# 06 — AI Integration (Cerebras · Groq · Gemini)

> The heart of NexusMind. A single **LLM Router** abstracts three providers behind one interface, with automatic fallback, streaming, caching, and per-call observability.

> ⚠️ **Model names evolve.** Treat every model name here as a configurable default (env var). Always confirm the live model list in each provider's console/docs before pinning.

---

## 1. Why three providers

| Provider | Superpower | Use it for |
|----------|------------|------------|
| **Cerebras** | Extreme throughput (~thousands of tokens/sec) | Default for chat, summaries, tags — instant feel |
| **Groq** | Very fast, great tool-use & structured output | Primary fallback; structured/JSON tasks |
| **Gemini** | 1M-token context, strong reasoning, multimodal, embeddings | Long documents, complex reasoning, embeddings |

Strategy: **speed-first with a reasoning escape hatch**. Default to Cerebras/Groq for snappy UX; route to Gemini when the task needs huge context or deeper reasoning. If a provider is down or rate-limited, the router falls through to the next.

---

## 2. Provider facts (as of 2026)

> Verify against official docs before shipping.

### Cerebras
- **SDK:** `cerebras-cloud-sdk` (Python) — also **OpenAI-compatible** at `https://api.cerebras.ai/v1`.
- **Auth:** `CEREBRAS_API_KEY`.
- **Representative models:** `llama-3.3-70b`, `qwen-3-32b`, `gpt-oss-120b`. _(Older `llama3.1-8b` is being deprecated — avoid.)_
- **Notes:** OpenAI Chat Completions shape; supports streaming.

### Groq
- **SDK:** `groq` (Python/Node) — also **OpenAI-compatible** at `https://api.groq.com/openai/v1`.
- **Auth:** `GROQ_API_KEY`.
- **Representative models:** `llama-3.3-70b-versatile`, `llama-3.1-8b-instant`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`.
- **Notes:** Strong tool-calling and structured output; supports streaming and the OpenAI Responses API.

### Gemini (Google AI)
- **SDK:** `google-genai` (the current SDK; replaces the older `google-generativeai`).
- **Auth:** `GEMINI_API_KEY` (Google AI Studio).
- **Representative models:** `gemini-2.5-pro` (reasoning), `gemini-2.5-flash` (price/perf, thinking), `gemini-2.5-flash-lite` (cheap, high-throughput). Newer 3.x preview models may exist.
- **Embeddings:** `text-embedding-004` / `gemini-embedding-*`.
- **Notes:** Up to ~1M-token context; multimodal; different request shape than OpenAI (use the SDK).

---

## 3. The LLM Router

### Interface
```python
# backend/app/ai/base.py
from dataclasses import dataclass
from typing import AsyncIterator, Literal

@dataclass
class ChatMessage:
    role: Literal["system", "user", "assistant"]
    content: str

@dataclass
class LLMResult:
    text: str
    provider: str
    model: str
    tokens_in: int
    tokens_out: int
    latency_ms: int

class LLMProvider:
    name: str
    async def chat(self, messages: list[ChatMessage], *, model: str | None = None,
                   max_tokens: int = 512, temperature: float = 0.4) -> LLMResult: ...
    async def stream(self, messages: list[ChatMessage], **kw) -> AsyncIterator[str]: ...
    async def healthy(self) -> bool: ...
```

### Router with fallback
```python
# backend/app/ai/router.py
class LLMRouter:
    def __init__(self, providers: list[LLMProvider], order: list[str]):
        self.providers = {p.name: p for p in providers}
        self.order = order  # e.g. ["cerebras", "groq", "gemini"]

    def _chain(self, preferred: str | None) -> list[str]:
        if preferred and preferred in self.providers:
            return [preferred] + [p for p in self.order if p != preferred]
        return self.order

    async def chat(self, messages, *, preferred=None, **kw) -> LLMResult:
        last_err = None
        for name in self._chain(preferred):
            provider = self.providers[name]
            try:
                return await provider.chat(messages, **kw)
            except Exception as e:           # rate limit, timeout, 5xx
                last_err = e
                continue                     # fall through to next provider
        raise AIUnavailable("All providers failed") from last_err

    async def stream(self, messages, *, preferred=None, **kw):
        for name in self._chain(preferred):
            provider = self.providers[name]
            try:
                async for token in provider.stream(messages, **kw):
                    yield token
                return
            except Exception:
                continue
        raise AIUnavailable("All providers failed")
```

This mirrors — and greatly improves on — the prototype's `ai_generate()` fallback (Ollama → HuggingFace). Now it's **Cerebras → Groq → Gemini**, configurable, with health checks and caching.

### Provider adapters (sketch)
```python
# Cerebras (OpenAI-compatible)
from cerebras.cloud.sdk import AsyncCerebras
class CerebrasProvider(LLMProvider):
    name = "cerebras"
    def __init__(self, key, model): self.client = AsyncCerebras(api_key=key); self.model = model
    async def chat(self, messages, *, model=None, max_tokens=512, temperature=0.4):
        r = await self.client.chat.completions.create(
            model=model or self.model,
            messages=[m.__dict__ for m in messages],
            max_tokens=max_tokens, temperature=temperature)
        # ...wrap into LLMResult...

# Groq (groq sdk or OpenAI sdk pointed at groq base_url)
from groq import AsyncGroq
class GroqProvider(LLMProvider):
    name = "groq"
    # same chat()/stream() shape

# Gemini (google-genai)
from google import genai
class GeminiProvider(LLMProvider):
    name = "gemini"
    def __init__(self, key, model): self.client = genai.Client(api_key=key); self.model = model
    async def chat(self, messages, ...):
        # convert messages → genai contents; call client.aio.models.generate_content(...)
```

> Cerebras and Groq are both OpenAI-compatible, so a single OpenAI-style adapter parameterized by `base_url` + `api_key` can serve both, with a separate adapter for Gemini.

---

## 4. AI features (ported & upgraded from prototype)

| Feature | Prototype | Production |
|---------|-----------|------------|
| **Summarize** | `ai_summarize()` | `/ai/summarize`, streaming, provider-routed |
| **Auto-tag** | `ai_tags()` | `/ai/tags`, structured output (JSON list) via Groq/Cerebras |
| **Suggest links** | `suggest_links()` keyword overlap | `/nodes/{id}/suggestions` **semantic** via embeddings |
| **RAG Q&A** | `ai_qa()` (stuffs all nodes) | `/chat/stream` with **vector retrieval + memory + citations** |

### Prompt templates
Centralize in `backend/app/ai/prompts.py`. Examples (kept tight to control tokens/cost):

```python
SUMMARIZE = "Summarize the following concisely and accurately:\n\n{text}\n\nSummary:"

TAGS = (
  "Suggest 3-5 short topical tags as a JSON array of lowercase strings. "
  "Return ONLY the JSON array.\n\nTitle: {title}\nContent: {content}"
)

RAG_SYSTEM = (
  "You are NexusMind, the user's knowledge assistant. "
  "Answer using ONLY the provided context from the user's notes. "
  "If the context is insufficient, say so. Be concise. Cite node titles you used."
)

RAG_USER = "Context:\n{context}\n\nConversation so far:\n{history}\n\nQuestion: {question}"
```

### Structured output (tags)
Prefer provider JSON/structured modes; always **defensively parse** (the prototype just split text — production validates with Pydantic and falls back to a regex/split if needed).

---

## 5. Streaming to the browser

- Backend exposes SSE (`/chat/stream`, optionally `/ai/summarize`).
- Router's `stream()` yields tokens; the route wraps each in an SSE `event: token`.
- Frontend reads the stream and appends tokens live (see [Frontend Design](./05-frontend-design.md) §6 and [API Design](./04-api-design.md) §4).

---

## 6. Caching, retries, limits

- **Cache:** Redis key = `sha256(provider:model:prompt:params)` → result, short TTL for idempotent tasks (summaries/tags). Cuts cost and latency; mirrors the spirit of not recomputing.
- **Retries:** exponential backoff on `429/5xx` (a couple of attempts) before falling through to the next provider.
- **Timeouts:** per-call timeout (e.g., 30–60s) so a slow provider triggers fallback fast.
- **Token budgets:** cap `max_tokens`; truncate/condense context (see RAG doc) to control cost.
- **Rate limits:** per-user limits on AI endpoints (see [Security](./12-security.md)).

---

## 7. Provider selection logic

```
preferred = user_settings.preferred_provider   # auto | cerebras | groq | gemini
task       = chat | summarize | tags | suggest

if preferred != "auto":           chain starts with preferred
elif task == "long_context":      prefer gemini
elif task in {"tags","structured"}: prefer groq (then cerebras)
else:                              prefer cerebras (speed)

# router always appends the remaining providers as fallbacks
```

---

## 8. Health & observability

- `GET /ai/providers` → live status + configured models (powers the dashboard's provider pill, like the prototype's AI-engine indicator).
- Every call logs `usage_events` (provider, model, tokens, latency) → cost dashboards & the user's usage page.
- Health checks (cheap ping) feed the router so it can skip a known-down provider.

---

## 9. Configuration (env)

```env
# Order is the fallback chain
AI_PROVIDER_ORDER=cerebras,groq,gemini

CEREBRAS_API_KEY=...
CEREBRAS_MODEL=llama-3.3-70b
CEREBRAS_BASE_URL=https://api.cerebras.ai/v1

GROQ_API_KEY=...
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_BASE_URL=https://api.groq.com/openai/v1

GEMINI_API_KEY=...
GEMINI_MODEL=gemini-2.5-flash

# Embeddings
EMBEDDING_PROVIDER=gemini          # gemini | local
EMBEDDING_MODEL=text-embedding-004 # or sentence-transformers model
EMBEDDING_DIM=768
```

Full list in [Environment Reference](./13-env-reference.md).

---

Next: **[07 — Memory & RAG](./07-memory-and-rag.md)**
