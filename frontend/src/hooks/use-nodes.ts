import {
  useQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";
import {
  fetchNodes,
  fetchNode,
  createNode,
  updateNode,
  deleteNode,
  seedDemoNodes,
  type NodeFilters,
  type NodeListResponse,
  type CreateNodeData,
  type UpdateNodeData,
  type Node,
} from "@/lib/nodes";

export function useNodes(filters?: NodeFilters) {
  return useQuery({
    queryKey: ["nodes", filters],
    queryFn: () => fetchNodes(filters),
  });
}

export function useNode(id: string) {
  return useQuery({
    queryKey: ["nodes", id],
    queryFn: () => fetchNode(id),
    enabled: !!id,
  });
}

export function useCreateNode() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: CreateNodeData) => createNode(data),
    onMutate: async (newNode) => {
      await queryClient.cancelQueries({ queryKey: ["nodes"] });
      const previous = queryClient.getQueriesData<NodeListResponse>({
        queryKey: ["nodes"],
      });
      queryClient.setQueriesData<NodeListResponse>(
        { queryKey: ["nodes"] },
        (old) => {
          if (!old) return old;
          const optimistic: Node = {
            id: `temp-${Date.now()}`,
            user_id: "",
            title: newNode.title,
            content: newNode.content || null,
            node_type: newNode.node_type || "note",
            tags: newNode.tags || null,
            meta: null,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
          };
          return {
            ...old,
            items: [optimistic, ...old.items],
            total: old.total + 1,
          };
        }
      );
      return { previous };
    },
    onError: (_err, _vars, context) => {
      if (context?.previous) {
        for (const [key, data] of context.previous) {
          queryClient.setQueryData(key, data);
        }
      }
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["nodes"] });
    },
  });
}

export function useUpdateNode() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: UpdateNodeData }) =>
      updateNode(id, data),
    onMutate: async ({ id, data }) => {
      await queryClient.cancelQueries({ queryKey: ["nodes", id] });
      const previousNode = queryClient.getQueryData<Node>(["nodes", id]);
      queryClient.setQueryData<Node>(["nodes", id], (old) => {
        if (!old) return old;
        return { ...old, ...data, updated_at: new Date().toISOString() };
      });
      return { previousNode };
    },
    onError: (_err, { id }, context) => {
      if (context?.previousNode) {
        queryClient.setQueryData(["nodes", id], context.previousNode);
      }
    },
    onSettled: (_data, _err, { id }) => {
      queryClient.invalidateQueries({ queryKey: ["nodes", id] });
      queryClient.invalidateQueries({ queryKey: ["nodes"] });
    },
  });
}

export function useDeleteNode() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteNode(id),
    onMutate: async (id) => {
      await queryClient.cancelQueries({ queryKey: ["nodes"] });
      const previous = queryClient.getQueriesData<NodeListResponse>({
        queryKey: ["nodes"],
      });
      queryClient.setQueriesData<NodeListResponse>(
        { queryKey: ["nodes"] },
        (old) => {
          if (!old) return old;
          return {
            ...old,
            items: old.items.filter((n) => n.id !== id),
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
      queryClient.invalidateQueries({ queryKey: ["nodes"] });
    },
  });
}

export function useSeedDemo() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => seedDemoNodes(),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["nodes"] });
      queryClient.invalidateQueries({ queryKey: ["edges"] });
    },
  });
}
