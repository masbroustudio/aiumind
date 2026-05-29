import { useQuery } from "@tanstack/react-query";
import {
  fetchSearch,
  fetchSuggestions,
  type SearchParams,
} from "@/lib/search";

export function useSearch(params: SearchParams | undefined) {
  return useQuery({
    queryKey: ["search", params],
    queryFn: () => fetchSearch(params!),
    enabled: !!params?.q,
  });
}

export function useNodeSuggestions(nodeId: string) {
  return useQuery({
    queryKey: ["suggestions", nodeId],
    queryFn: () => fetchSuggestions(nodeId),
    enabled: !!nodeId,
  });
}
