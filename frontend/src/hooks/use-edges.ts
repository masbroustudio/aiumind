import {
  useQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";
import {
  fetchEdges,
  createEdge,
  deleteEdge,
  type CreateEdgeData,
  type EdgeListResponse,
} from "@/lib/edges";

export function useEdges(nodeId?: string) {
  return useQuery({
    queryKey: ["edges", nodeId],
    queryFn: () => fetchEdges(nodeId),
  });
}

export function useCreateEdge() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: CreateEdgeData) => createEdge(data),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["edges"] });
      queryClient.invalidateQueries({ queryKey: ["nodes"] });
    },
  });
}

export function useDeleteEdge() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteEdge(id),
    onMutate: async (id) => {
      await queryClient.cancelQueries({ queryKey: ["edges"] });
      const previous = queryClient.getQueriesData<EdgeListResponse>({
        queryKey: ["edges"],
      });
      queryClient.setQueriesData<EdgeListResponse>(
        { queryKey: ["edges"] },
        (old) => {
          if (!old) return old;
          return {
            ...old,
            items: old.items.filter((e) => e.id !== id),
            total: old.total - 1,
          };
        }
      );
      return { previous };
    },
    onError: (_err, _id, context) => {
      if (context?.previous) {
        for (const [key, data] of context.previous) {
          queryClient.setQueryData(key, data);
        }
      }
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["edges"] });
      queryClient.invalidateQueries({ queryKey: ["nodes"] });
    },
  });
}
