import { apiFetch } from "./api-client";

export interface Edge {
  id: string;
  user_id: string;
  source_id: string;
  target_id: string;
  relation: string;
  meta: Record<string, unknown> | null;
  created_at: string;
}

export interface EdgeListResponse {
  items: Edge[];
  total: number;
}

export interface CreateEdgeData {
  source_id: string;
  target_id: string;
  relation?: string;
}

export async function fetchEdges(nodeId?: string): Promise<EdgeListResponse> {
  const qs = nodeId ? `?node_id=${nodeId}` : "";
  return apiFetch<EdgeListResponse>(`/edges${qs}`);
}

export async function createEdge(data: CreateEdgeData): Promise<Edge> {
  return apiFetch<Edge>("/edges", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function deleteEdge(id: string): Promise<void> {
  return apiFetch<void>(`/edges/${id}`, {
    method: "DELETE",
  });
}
