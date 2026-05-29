import { apiFetch } from "./api-client";

export interface GraphNode {
  id: string;
  label: string;
  type: string;
  tags: string[] | null;
  degree: number;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  relation: string;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export async function fetchGraph(): Promise<GraphData> {
  return apiFetch<GraphData>("/graph");
}
