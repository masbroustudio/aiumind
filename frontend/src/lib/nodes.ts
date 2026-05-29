import { apiFetch } from "./api-client";

export interface Node {
  id: string;
  user_id: string;
  title: string;
  content: string | null;
  node_type: string;
  tags: string[] | null;
  meta: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export interface NodeListResponse {
  items: Node[];
  total: number;
  has_more: boolean;
}

export interface CreateNodeData {
  title: string;
  content?: string;
  node_type?: string;
  tags?: string[];
}

export interface UpdateNodeData {
  title?: string;
  content?: string;
  node_type?: string;
  tags?: string[];
}

export interface NodeFilters {
  type?: string;
  search?: string;
  tags?: string;
  limit?: number;
  offset?: number;
}

export async function fetchNodes(params?: NodeFilters): Promise<NodeListResponse> {
  const searchParams = new URLSearchParams();
  if (params?.type) searchParams.set("type", params.type);
  if (params?.search) searchParams.set("search", params.search);
  if (params?.tags) searchParams.set("tags", params.tags);
  if (params?.limit) searchParams.set("limit", String(params.limit));
  if (params?.offset) searchParams.set("offset", String(params.offset));
  const qs = searchParams.toString();
  return apiFetch<NodeListResponse>(`/nodes${qs ? `?${qs}` : ""}`);
}

export async function fetchNode(id: string): Promise<Node> {
  return apiFetch<Node>(`/nodes/${id}`);
}

export async function createNode(data: CreateNodeData): Promise<Node> {
  return apiFetch<Node>("/nodes", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function updateNode(id: string, data: UpdateNodeData): Promise<Node> {
  return apiFetch<Node>(`/nodes/${id}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function deleteNode(id: string): Promise<void> {
  return apiFetch<void>(`/nodes/${id}`, {
    method: "DELETE",
  });
}

export async function seedDemoNodes(): Promise<Node[]> {
  return apiFetch<Node[]>("/nodes/seed-demo", {
    method: "POST",
  });
}
