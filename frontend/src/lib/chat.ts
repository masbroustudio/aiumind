import { apiFetch } from "./api-client";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

// --- Types ---

export interface ChatThread {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  id: string;
  thread_id: string;
  role: "user" | "assistant";
  content: string;
  provider: string | null;
  model: string | null;
  cited_node_ids: string[];
  tokens_in: number | null;
  tokens_out: number | null;
  created_at: string;
}

export interface ThreadDetail {
  thread: ChatThread;
  messages: ChatMessage[];
}

// --- API functions ---

export async function fetchThreads(): Promise<ChatThread[]> {
  const data = await apiFetch<{ threads: ChatThread[] }>("/chat/threads");
  return data.threads;
}

export async function createThread(title?: string): Promise<ChatThread> {
  return apiFetch<ChatThread>("/chat/threads", {
    method: "POST",
    body: JSON.stringify({ title }),
  });
}

export async function fetchThread(id: string): Promise<ThreadDetail> {
  return apiFetch<ThreadDetail>(`/chat/threads/${id}`);
}

export async function deleteThread(id: string): Promise<void> {
  return apiFetch<void>(`/chat/threads/${id}`, {
    method: "DELETE",
  });
}

// --- SSE streaming ---

export interface StreamChatParams {
  thread_id?: string;
  question: string;
  preferred_provider?: string;
}

export interface StreamChatCallbacks {
  onMeta: (data: { thread_id: string; provider: string; model: string }) => void;
  onToken: (delta: string) => void;
  onCitations: (node_ids: string[]) => void;
  onDone: (data: { tokens_in: number; tokens_out: number; latency_ms: number }) => void;
  onError?: (err: Error) => void;
}

export async function streamChat(
  params: StreamChatParams,
  callbacks: StreamChatCallbacks
): Promise<void> {
  const res = await fetch(`${API_BASE}/chat/stream`, {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });

  if (!res.ok) {
    const err = new Error(`Chat request failed with status ${res.status}`);
    callbacks.onError?.(err);
    throw err;
  }

  const reader = res.body?.getReader();
  if (!reader) {
    const err = new Error("No readable stream in response");
    callbacks.onError?.(err);
    throw err;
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
          switch (currentEvent) {
            case "meta":
              callbacks.onMeta(data);
              break;
            case "token":
              callbacks.onToken(data.delta);
              break;
            case "citations":
              callbacks.onCitations(data.node_ids);
              break;
            case "done":
              callbacks.onDone(data);
              break;
          }
        } catch {
          // skip unparseable lines
        }
      }
    }
  }
}
