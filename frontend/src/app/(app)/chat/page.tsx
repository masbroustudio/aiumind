"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { useThreads, useThread, useDeleteThread } from "@/hooks/use-chat";
import { streamChat, type ChatMessage } from "@/lib/chat";
import { ThreadSidebar } from "@/components/chat/thread-sidebar";
import { MessageBubble } from "@/components/chat/message-bubble";
import { ChatInput } from "@/components/chat/chat-input";
import { SuggestedPrompts } from "@/components/chat/suggested-prompts";

export default function ChatPage() {
  const [activeThreadId, setActiveThreadId] = useState<string | null>(null);
  const [streamingMessages, setStreamingMessages] = useState<ChatMessage[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const { data: threads } = useThreads();
  const { data: threadDetail, refetch: refetchThread } = useThread(activeThreadId);
  const deleteThreadMutation = useDeleteThread();

  // Messages to display: persisted messages from thread detail, plus any streaming messages
  const persistedMessages = threadDetail?.messages || [];
  const displayMessages = isStreaming ? streamingMessages : persistedMessages;

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [displayMessages.length]);

  const handleNewChat = useCallback(() => {
    setActiveThreadId(null);
    setStreamingMessages([]);
  }, []);

  const handleDeleteThread = useCallback(
    (id: string) => {
      deleteThreadMutation.mutate(id);
      if (activeThreadId === id) {
        setActiveThreadId(null);
        setStreamingMessages([]);
      }
    },
    [deleteThreadMutation, activeThreadId]
  );

  const handleSend = useCallback(
    async (question: string) => {
      if (isStreaming) return;

      setIsStreaming(true);

      // Build the user message for optimistic display
      const userMessage: ChatMessage = {
        id: `temp-user-${Date.now()}`,
        thread_id: activeThreadId || "",
        role: "user",
        content: question,
        provider: null,
        model: null,
        cited_node_ids: [],
        tokens_in: null,
        tokens_out: null,
        created_at: new Date().toISOString(),
      };

      // Start with existing persisted messages + new user message
      const baseMessages = [...persistedMessages, userMessage];
      setStreamingMessages(baseMessages);

      // Create a placeholder assistant message
      const assistantMessage: ChatMessage = {
        id: `temp-assistant-${Date.now()}`,
        thread_id: activeThreadId || "",
        role: "assistant",
        content: "",
        provider: null,
        model: null,
        cited_node_ids: [],
        tokens_in: null,
        tokens_out: null,
        created_at: new Date().toISOString(),
      };

      setStreamingMessages([...baseMessages, assistantMessage]);

      let currentContent = "";
      let currentThreadId = activeThreadId;

      try {
        await streamChat(
          {
            thread_id: activeThreadId || undefined,
            question,
          },
          {
            onMeta: (meta) => {
              currentThreadId = meta.thread_id;
              setActiveThreadId(meta.thread_id);
              setStreamingMessages((prev) => {
                const updated = [...prev];
                const last = updated[updated.length - 1];
                if (last && last.role === "assistant") {
                  updated[updated.length - 1] = {
                    ...last,
                    thread_id: meta.thread_id,
                    provider: meta.provider,
                    model: meta.model,
                  };
                }
                return updated;
              });
            },
            onToken: (delta) => {
              currentContent += delta;
              setStreamingMessages((prev) => {
                const updated = [...prev];
                const last = updated[updated.length - 1];
                if (last && last.role === "assistant") {
                  updated[updated.length - 1] = {
                    ...last,
                    content: currentContent,
                  };
                }
                return updated;
              });
            },
            onCitations: (node_ids) => {
              setStreamingMessages((prev) => {
                const updated = [...prev];
                const last = updated[updated.length - 1];
                if (last && last.role === "assistant") {
                  updated[updated.length - 1] = {
                    ...last,
                    cited_node_ids: node_ids,
                  };
                }
                return updated;
              });
            },
            onDone: (data) => {
              setStreamingMessages((prev) => {
                const updated = [...prev];
                const last = updated[updated.length - 1];
                if (last && last.role === "assistant") {
                  updated[updated.length - 1] = {
                    ...last,
                    tokens_in: data.tokens_in,
                    tokens_out: data.tokens_out,
                  };
                }
                return updated;
              });
            },
            onError: (err) => {
              setStreamingMessages((prev) => {
                const updated = [...prev];
                const last = updated[updated.length - 1];
                if (last && last.role === "assistant") {
                  updated[updated.length - 1] = {
                    ...last,
                    content: `Error: ${err.message}`,
                  };
                }
                return updated;
              });
            },
          }
        );
      } catch {
        // Error already handled via onError callback
      } finally {
        setIsStreaming(false);
        // Refetch thread to get persisted messages
        if (currentThreadId) {
          setActiveThreadId(currentThreadId);
          refetchThread();
        }
      }
    },
    [isStreaming, activeThreadId, persistedMessages, refetchThread]
  );

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* Thread sidebar */}
      <ThreadSidebar
        threads={threads || []}
        activeThreadId={activeThreadId}
        onSelectThread={setActiveThreadId}
        onNewChat={handleNewChat}
        onDeleteThread={handleDeleteThread}
      />

      {/* Main chat area */}
      <div className="flex flex-1 flex-col">
        {displayMessages.length === 0 && !isStreaming ? (
          <SuggestedPrompts onSelect={handleSend} />
        ) : (
          <>
            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-6">
              <div className="mx-auto flex max-w-3xl flex-col gap-4">
                {displayMessages.map((msg) => (
                  <MessageBubble key={msg.id} message={msg} />
                ))}
                <div ref={messagesEndRef} />
              </div>
            </div>
          </>
        )}

        {/* Input area */}
        <ChatInput onSend={handleSend} disabled={isStreaming} />
      </div>
    </div>
  );
}
