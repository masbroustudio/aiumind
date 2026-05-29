import { apiFetch } from "./api-client";
import type { Node } from "./nodes";

export interface SearchResult {
  node: Node;
  score: number;
  matched: string;
  snippet: string | null;
}

export interface SearchResponse {
  results: SearchResult[];
  mode: string;
  total: number;
}

export interface SearchParams {
  q: string;
  mode?: "hybrid" | "semantic" | "lexical";
  type?: string;
  tags?: string;
  limit?: number;
}

export interface SuggestionResult {
  node: Node;
  score: number;
}

export interface SuggestionsResponse {
  suggestions: SuggestionResult[];
}

export async function fetchSearch(params: SearchParams): Promise<SearchResponse> {
  const searchParams = new URLSearchParams();
  searchParams.set("q", params.q);
  if (params.mode) searchParams.set("mode", params.mode);
  if (params.type) searchParams.set("type", params.type);
  if (params.tags) searchParams.set("tags", params.tags);
  if (params.limit) searchParams.set("limit", String(params.limit));
  return apiFetch<SearchResponse>(`/search?${searchParams.toString()}`);
}

export async function fetchSuggestions(nodeId: string): Promise<SuggestionsResponse> {
  return apiFetch<SuggestionsResponse>(`/nodes/${nodeId}/suggestions`);
}
