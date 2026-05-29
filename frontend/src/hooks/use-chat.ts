import {
  useQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";
import {
  fetchThreads,
  fetchThread,
  createThread,
  deleteThread,
  type ChatThread,
  type ThreadDetail,
} from "@/lib/chat";

export function useThreads() {
  return useQuery<ChatThread[]>({
    queryKey: ["threads"],
    queryFn: () => fetchThreads(),
  });
}

export function useThread(id: string | null) {
  return useQuery<ThreadDetail>({
    queryKey: ["threads", id],
    queryFn: () => fetchThread(id!),
    enabled: !!id,
  });
}

export function useCreateThread() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (title?: string) => createThread(title),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["threads"] });
    },
  });
}

export function useDeleteThread() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteThread(id),
    onMutate: async (id) => {
      await queryClient.cancelQueries({ queryKey: ["threads"] });
      const previous = queryClient.getQueryData<ChatThread[]>(["threads"]);
      queryClient.setQueryData<ChatThread[]>(["threads"], (old) =>
        old ? old.filter((t) => t.id !== id) : old
      );
      return { previous };
    },
    onError: (_err, _id, context) => {
      if (context?.previous) {
        queryClient.setQueryData(["threads"], context.previous);
      }
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["threads"] });
    },
  });
}
