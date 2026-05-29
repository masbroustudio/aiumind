import { useQuery } from "@tanstack/react-query";
import { fetchGraph, type GraphData } from "@/lib/graph";

export function useGraph() {
  return useQuery<GraphData>({
    queryKey: ["graph"],
    queryFn: fetchGraph,
  });
}
