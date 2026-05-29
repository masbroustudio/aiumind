SUMMARIZE_PROMPT = (
    "Summarize the following concisely and accurately:\n\n{text}\n\nSummary:"
)

TAGS_PROMPT = (
    "Suggest 3-5 short topical tags as a JSON array of lowercase strings. "
    "Return ONLY the JSON array.\n\nTitle: {title}\nContent: {content}"
)
