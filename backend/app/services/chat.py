import json
import logging
import time
import uuid
from collections.abc import AsyncIterator

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.node import Node
from app.models.usage_event import UsageEvent
from app.repositories import chat as chat_repo
from app.repositories import node_chunk as chunk_repo
from app.services.embedding import EmbeddingService, get_embedding_service
from app.services.llm.prompts import RAG_SYSTEM, RAG_USER
from app.services.llm.router import LLMRouter

logger = logging.getLogger(__name__)


class ChatService:
    """RAG chat service orchestrating retrieval + LLM streaming."""

    def __init__(self, router: LLMRouter, embedding_service: EmbeddingService):
        self._router = router
        self._embedding = embedding_service

    async def stream_answer(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        question: str,
        thread_id: uuid.UUID | None = None,
        preferred_provider: str | None = None,
    ) -> AsyncIterator[str]:
        """Stream a RAG answer, yielding SSE-formatted events."""
        start = time.perf_counter()

        # (a) Create thread if needed
        if thread_id is None:
            title = question[:50].strip() or "New chat"
            thread = await chat_repo.create_thread(db, user_id, title)
            thread_id = thread.id
        else:
            thread = await chat_repo.get_thread_by_id(db, thread_id, user_id)
            if not thread:
                yield f"event: error\ndata: {json.dumps({'error': 'Thread not found'})}\n\n"
                return

        # (b) Load recent messages for conversation history BEFORE persisting
        # the user message, to avoid duplicating the question in the prompt.
        recent_messages = await chat_repo.get_recent_messages(
            db, thread_id, limit=settings.CHAT_MEMORY_TURNS
        )
        history_parts: list[str] = []
        for msg in recent_messages:
            if msg.role == "user":
                history_parts.append(f"User: {msg.content}")
            elif msg.role == "assistant":
                history_parts.append(f"Assistant: {msg.content}")
        history_block = "\n".join(history_parts) if history_parts else "None"

        # (c) Persist user message and update thread timestamp
        await chat_repo.create_message(db, thread_id, role="user", content=question)
        await chat_repo.touch_thread(db, thread_id)
        await db.commit()

        # (d) Embed the question
        embeddings = await self._embedding.embed([question])
        query_embedding = embeddings[0]

        # (e) Semantic search on node_chunks
        search_results = await chunk_repo.semantic_search(
            db, user_id, query_embedding, limit=settings.RAG_TOP_K
        )

        # (f) Filter by RAG_MIN_SCORE
        filtered_results = [
            (node_id, content, score)
            for node_id, content, score in search_results
            if score >= settings.RAG_MIN_SCORE
        ]

        # (g) Build context block with node titles (batched query)
        cited_node_ids: list[uuid.UUID] = []
        context_parts: list[str] = []
        seen_node_ids: set[uuid.UUID] = set()

        # Collect unique node_ids first
        for node_id, _content, _score in filtered_results:
            if node_id not in seen_node_ids:
                seen_node_ids.add(node_id)
                cited_node_ids.append(node_id)

        # Batch-fetch all node titles in a single query
        node_title_map: dict[uuid.UUID, str] = {}
        if cited_node_ids:
            result = await db.execute(
                select(Node).where(Node.id.in_(cited_node_ids))
            )
            for node in result.scalars().all():
                node_title_map[node.id] = node.title

        # Build context parts using the pre-fetched titles
        for node_id, content, score in filtered_results:
            title = node_title_map.get(node_id, "Untitled")
            context_parts.append(f"[{title}]\n{content}")

        context_block = (
            "\n\n".join(context_parts) if context_parts
            else "No relevant context found."
        )

        # (h) Compose messages array
        messages = [
            {"role": "system", "content": RAG_SYSTEM},
            {
                "role": "user",
                "content": RAG_USER.format(
                    context=context_block,
                    history=history_block,
                    question=question,
                ),
            },
        ]

        # (i) Call LLMRouter.stream()
        provider_name, token_iterator = await self._router.stream(
            messages,
            preferred=preferred_provider,
            max_tokens=settings.AI_MAX_TOKENS,
            temperature=0.7,
        )

        model_name = self._get_model_for_provider(provider_name)

        # (j) Yield SSE events
        # meta event
        meta = {
            "thread_id": str(thread_id),
            "provider": provider_name,
            "model": model_name,
        }
        yield f"event: meta\ndata: {json.dumps(meta)}\n\n"

        # token events
        collected: list[str] = []
        async for token in token_iterator:
            collected.append(token)
            yield f"event: token\ndata: {json.dumps({'delta': token})}\n\n"

        # citations event
        citations_data = {
            "node_ids": [str(nid) for nid in cited_node_ids],
        }
        yield f"event: citations\ndata: {json.dumps(citations_data)}\n\n"

        # done event with usage stats
        latency_ms = (time.perf_counter() - start) * 1000
        full_content = "".join(collected)
        # NOTE: Token counts are approximate (word_count * 2). They do not
        # reflect actual BPE tokenization and may be inaccurate for code, URLs,
        # or non-Latin scripts. Replace with provider-reported token counts when
        # available.
        tokens_in = len(question.split()) * 2
        tokens_out = len(full_content.split()) * 2

        done_data = {
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "latency_ms": round(latency_ms),
        }
        yield f"event: done\ndata: {json.dumps(done_data)}\n\n"

        # (k) Persist assistant message and update thread timestamp
        # TODO: The done event has already been sent to the client at this
        # point. If the commit below fails, the assistant message is lost
        # without the client knowing. A more robust approach would require
        # client-side reconciliation or a write-ahead buffer.
        try:
            await chat_repo.create_message(
                db,
                thread_id,
                role="assistant",
                content=full_content,
                provider=provider_name,
                model=model_name,
                cited_node_ids=cited_node_ids,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
            )

            # Log usage event
            event = UsageEvent(
                user_id=user_id,
                kind="chat",
                provider=provider_name,
                model=model_name,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
                latency_ms=latency_ms,
            )
            db.add(event)
            await chat_repo.touch_thread(db, thread_id)
            await db.commit()
        except Exception as e:
            logger.warning(f"Failed to persist assistant message or usage: {e}")

    def _get_model_for_provider(self, provider_name: str) -> str:
        """Get the configured model name for a provider."""
        model_map = {
            "cerebras": settings.CEREBRAS_MODEL,
            "groq": settings.GROQ_MODEL,
            "gemini": settings.GEMINI_MODEL,
        }
        return model_map.get(provider_name, "unknown")


_chat_service: ChatService | None = None


async def get_chat_service() -> ChatService:
    """Factory function to build the chat service."""
    global _chat_service

    if _chat_service is not None:
        return _chat_service

    from app.services.ai import get_ai_service

    ai_service = await get_ai_service()
    embedding_service = get_embedding_service()

    _chat_service = ChatService(
        router=ai_service.router,
        embedding_service=embedding_service,
    )
    return _chat_service


def reset_chat_service() -> None:
    """Reset the cached chat service (useful for testing)."""
    global _chat_service
    _chat_service = None
