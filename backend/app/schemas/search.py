from pydantic import BaseModel

from app.schemas.node import NodeResponse


class SearchResult(BaseModel):
    node: NodeResponse
    score: float
    matched: str
    snippet: str | None = None


class SearchResponse(BaseModel):
    results: list[SearchResult]
    mode: str
    total: int


class SuggestionResult(BaseModel):
    node: NodeResponse
    score: float


class SuggestionsResponse(BaseModel):
    suggestions: list[SuggestionResult]
