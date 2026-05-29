"use client";

import Link from "next/link";
import { Sparkles } from "lucide-react";
import { useNodeSuggestions } from "@/hooks/use-search";
import { NodeBadge } from "./node-badge";
import { Skeleton } from "@/components/ui/skeleton";

interface NodeSuggestionsProps {
  nodeId: string;
}

export function NodeSuggestions({ nodeId }: NodeSuggestionsProps) {
  const { data, isLoading } = useNodeSuggestions(nodeId);

  return (
    <div className="flex flex-col gap-4">
      <h2 className="text-lg font-semibold text-foreground flex items-center gap-2">
        <Sparkles className="size-4" />
        Similar Nodes
      </h2>

      {isLoading ? (
        <div className="flex flex-col gap-2">
          <Skeleton className="h-12 w-full" />
          <Skeleton className="h-12 w-full" />
          <Skeleton className="h-12 w-full" />
        </div>
      ) : data && data.suggestions.length > 0 ? (
        <div className="flex flex-col gap-2">
          {data.suggestions.map((suggestion) => (
            <div
              key={suggestion.node.id}
              className="flex items-center justify-between rounded-lg border border-border/50 bg-card px-4 py-2"
            >
              <div className="flex items-center gap-3 min-w-0">
                <NodeBadge nodeType={suggestion.node.node_type} showLabel={false} />
                <Link
                  href={`/nodes/${suggestion.node.id}`}
                  className="truncate text-sm font-medium text-foreground hover:text-gold transition-colors"
                >
                  {suggestion.node.title}
                </Link>
              </div>
              <span className="shrink-0 ml-3 text-xs text-muted-foreground">
                {Math.round(suggestion.score * 100)}% similar
              </span>
            </div>
          ))}
        </div>
      ) : (
        <p className="text-sm text-muted-foreground">No similar nodes found.</p>
      )}
    </div>
  );
}
