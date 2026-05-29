SUMMARIZE_PROMPT = (
    "Summarize the following concisely and accurately:\n\n{text}\n\nSummary:"
)

TAGS_PROMPT = (
    "Suggest 3-5 short topical tags as a JSON array of lowercase strings. "
    "Return ONLY the JSON array.\n\nTitle: {title}\nContent: {content}"
)

RAG_SYSTEM = (
    "You are a knowledgeable assistant that answers questions based on the user's "
    "personal knowledge base. Use ONLY the provided context to answer. "
    "If the context does not contain enough information, say so honestly. "
    "Cite sources by referencing their titles in square brackets, e.g. [Title]."
)

RAG_USER = (
    "Context:\n{context}\n\n"
    "Conversation history:\n{history}\n\n"
    "Question: {question}"
)
