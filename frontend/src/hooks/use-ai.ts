import { useQuery, useMutation } from "@tanstack/react-query";
import {
  fetchProviders,
  fetchTags,
  type TagsRequest,
  type TagsResponse,
  type ProvidersResponse,
} from "@/lib/ai";

export function useProviders() {
  return useQuery<ProvidersResponse>({
    queryKey: ["ai", "providers"],
    queryFn: fetchProviders,
  });
}

export function useTags() {
  return useMutation<TagsResponse, Error, TagsRequest>({
    mutationFn: fetchTags,
  });
}
