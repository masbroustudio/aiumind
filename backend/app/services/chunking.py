import re

from app.core.config import settings


def _count_tokens(text: str) -> int:
    """Approximate token count by splitting on whitespace."""
    return len(text.split())


def chunk_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    """Split text into chunks based on sentence boundaries with token overlap.

    Args:
        text: The text to chunk.
        chunk_size: Max tokens per chunk (defaults to settings.CHUNK_SIZE_TOKENS).
        overlap: Token overlap between chunks (defaults to settings.CHUNK_OVERLAP_TOKENS).

    Returns:
        List of chunk strings.
    """
    if not text or not text.strip():
        return []

    if chunk_size is None:
        chunk_size = settings.CHUNK_SIZE_TOKENS
    if overlap is None:
        overlap = settings.CHUNK_OVERLAP_TOKENS

    # Split by sentence boundaries (period+space, newlines, or multiple newlines)
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return []

    chunks: list[str] = []
    current_sentences: list[str] = []
    current_tokens = 0

    for sentence in sentences:
        sentence_tokens = _count_tokens(sentence)

        # If a single sentence exceeds chunk_size, add it as its own chunk
        if sentence_tokens > chunk_size:
            if current_sentences:
                chunks.append(" ".join(current_sentences))
                current_sentences = []
                current_tokens = 0
            chunks.append(sentence)
            continue

        if current_tokens + sentence_tokens > chunk_size and current_sentences:
            # Save current chunk
            chunks.append(" ".join(current_sentences))

            # Calculate overlap: keep trailing sentences that fit within overlap tokens
            overlap_sentences: list[str] = []
            overlap_tokens = 0
            for s in reversed(current_sentences):
                s_tokens = _count_tokens(s)
                if overlap_tokens + s_tokens <= overlap:
                    overlap_sentences.insert(0, s)
                    overlap_tokens += s_tokens
                else:
                    break

            current_sentences = overlap_sentences
            current_tokens = overlap_tokens

        current_sentences.append(sentence)
        current_tokens += sentence_tokens

    # Add the last chunk
    if current_sentences:
        chunks.append(" ".join(current_sentences))

    return chunks
