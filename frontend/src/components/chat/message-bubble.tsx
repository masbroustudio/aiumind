"use client";

import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import type { ChatMessage } from "@/lib/chat";

interface MessageBubbleProps {
  message: ChatMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div
      className={cn("flex w-full", isUser ? "justify-end" : "justify-start")}
    >
      <div
        className={cn(
          "max-w-[80%] rounded-xl px-4 py-2.5",
          isUser
            ? "bg-muted text-foreground"
            : "bg-muted/50 text-foreground"
        )}
      >
        <p className="whitespace-pre-wrap text-sm">{message.content}</p>
        {!isUser && message.provider && (
          <p className="mt-1 text-[10px] text-muted-foreground">
            {message.provider}
          </p>
        )}
        {!isUser && message.cited_node_ids && message.cited_node_ids.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1">
            {message.cited_node_ids.map((nodeId) => (
              <Link key={nodeId} href={`/nodes/${nodeId}`}>
                <Badge variant="secondary" className="cursor-pointer text-[10px]">
                  Source
                </Badge>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
