import { apiFetch } from "./api-client";

export interface RecentNode {
  id: string;
  title: string;
  node_type: string;
  created_at: string;
}

export interface DashboardStats {
  total_nodes: number;
  total_edges: number;
  avg_links: number;
  most_common_type: string | null;
  type_distribution: Record<string, number>;
  recent_nodes: RecentNode[];
}

export async function fetchDashboardStats(): Promise<DashboardStats> {
  return apiFetch<DashboardStats>("/dashboard/stats");
}
