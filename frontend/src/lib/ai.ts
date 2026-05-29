import { apiFetch } from "./api-client";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

// --- Types ---

export interface SummarizeRequest {
  content: string;
  max_length?: number;
}

export interface TagsRequest {
  title: string;
  content?: string;
}

export interface TagsResponse {
  tags: string[];
}

export interface ProviderStatus {
  name: string;
  healthy: boolean;
  model: string;
  latency_ms?: number;
}

export interface ProvidersResponse {
  providers: ProviderStatus[];
}

// --- API functions ---

export async function streamSummarize(
  request: SummarizeRequest,
  onToken: (delta: string) => void,
  onDone?: (meta: Record<string, unknown>) => void
): Promise<void> {
  const res = await fetch(`${API_BASE}/ai/summarize`, {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });

  if (!res.ok) {
    throw new Error(`Summarize request failed with status ${res.status}`);
  }

  const reader = res.body?.getReader();
  if (!reader) {
    throw new Error("No readable stream in response");
  }

  const decoder = new TextDecoder();
  let buffer = "";
  let currentEvent = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() || "";

    for (const line of lines) {
      if (line.startsWith("event: ")) {
        currentEvent = line.slice(7).trim();
      } else if (line.startsWith("data: ")) {
        const dataStr = line.slice(6);
        try {
          const data = JSON.parse(dataStr);
          if (currentEvent === "token" && data.delta) {
            onToken(data.delta);
          } else if (currentEvent === "done") {
            onDone?.(data);
          }
        } catch {
          // skip unparseable lines
        }
      }
    }
  }
}

export async function fetchTags(request: TagsRequest): Promise<TagsResponse> {
  return apiFetch<TagsResponse>("/ai/tags", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function fetchProviders(): Promise<ProvidersResponse> {
  return apiFetch<ProvidersResponse>("/ai/providers");
}
