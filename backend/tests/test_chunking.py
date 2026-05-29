from app.services.chunking import chunk_text


def test_chunk_text_empty():
    """Empty text returns empty list."""
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_chunk_text_single_short():
    """Short text that fits in one chunk."""
    text = "This is a simple sentence."
    chunks = chunk_text(text, chunk_size=100, overlap=10)
    assert len(chunks) == 1
    assert chunks[0] == "This is a simple sentence."


def test_chunk_text_multiple_sentences():
    """Multiple sentences that fit in one chunk."""
    text = "First sentence. Second sentence. Third sentence."
    chunks = chunk_text(text, chunk_size=100, overlap=5)
    assert len(chunks) == 1


def test_chunk_text_splitting():
    """Text that needs to be split into multiple chunks."""
    # Create text with many sentences that will exceed chunk size
    sentences = [f"This is sentence number {i} with some content." for i in range(20)]
    text = " ".join(sentences)
    chunks = chunk_text(text, chunk_size=30, overlap=5)
    assert len(chunks) > 1
    # Every chunk should be non-empty
    for chunk in chunks:
        assert len(chunk.strip()) > 0


def test_chunk_text_overlap():
    """Verify overlap behavior between chunks."""
    # Create sentences with known word counts
    sentences = [f"Word{i}a Word{i}b Word{i}c Word{i}d Word{i}e." for i in range(10)]
    text = " ".join(sentences)
    chunks = chunk_text(text, chunk_size=10, overlap=5)

    # There should be multiple chunks
    assert len(chunks) > 1

    # Check that chunks share some content (overlap)
    if len(chunks) >= 2:
        # The end of one chunk should overlap with the beginning of the next
        first_words = set(chunks[0].split())
        second_words = set(chunks[1].split())
        # There should be some overlap in words
        overlap_words = first_words & second_words
        assert len(overlap_words) > 0


def test_chunk_text_newline_splitting():
    """Text with newlines should be split at newline boundaries."""
    text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
    chunks = chunk_text(text, chunk_size=100, overlap=5)
    assert len(chunks) == 1
    # All paragraphs should be joined
    assert "First paragraph." in chunks[0]
    assert "Second paragraph." in chunks[0]


def test_chunk_text_long_single_sentence():
    """A single sentence longer than chunk_size is its own chunk."""
    words = " ".join([f"word{i}" for i in range(50)])
    text = words + "."
    chunks = chunk_text(text, chunk_size=10, overlap=3)
    # The long sentence should appear as its own chunk
    assert any(len(c.split()) > 10 for c in chunks)


def test_chunk_text_defaults():
    """chunk_text works with default settings values."""
    text = "A simple test. With two sentences."
    chunks = chunk_text(text)
    assert len(chunks) >= 1
