"use client";

import Link from "next/link";
import { Pencil, Trash2 } from "lucide-react";
import { NodeBadge } from "./node-badge";
import { Badge } from "@/components/ui/badge";
import type { Node } from "@/lib/nodes";

interface NodeCardProps {
  node: Node;
  onEdit?: (node: Node) => void;
  onDelete?: (node: Node) => void;
}

export function NodeCard({ node, onEdit, onDelete }: NodeCardProps) {
  const formattedDate = new Date(node.created_at).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });

  const isOptimistic = node.id.startsWith("temp-");

  return (
    <div className="group relative flex flex-col gap-3 rounded-xl border border-border/50 bg-card p-4 transition-colors hover:border-border">
      <div className="flex items-start justify-between gap-2">
        {isOptimistic ? (
          <div className="flex-1 min-w-0">
            <h3 className="truncate text-sm font-medium text-foreground/50">
              {node.title}
            </h3>
          </div>
        ) : (
          <Link href={`/nodes/${node.id}`} className="flex-1 min-w-0">
            <h3 className="truncate text-sm font-medium text-foreground group-hover:text-gold transition-colors">
              {node.title}
            </h3>
          </Link>
        )}
        <div className="flex shrink-0 items-center gap-1 opacity-0 transition-opacity group-hover:opacity-100">
          {onEdit && (
            <button
              onClick={(e) => {
                e.preventDefault();
                onEdit(node);
              }}
              className="rounded p-1 text-muted-foreground hover:text-foreground hover:bg-muted"
            >
              <Pencil className="size-3.5" />
            </button>
          )}
          {onDelete && (
            <button
              onClick={(e) => {
                e.preventDefault();
                onDelete(node);
              }}
              className="rounded p-1 text-muted-foreground hover:text-destructive hover:bg-destructive/10"
            >
              <Trash2 className="size-3.5" />
            </button>
          )}
        </div>
      </div>

      <div className="flex items-center gap-2">
        <NodeBadge nodeType={node.node_type} />
      </div>

      {node.content && (
        <p className="line-clamp-2 text-xs text-muted-foreground">
          {node.content}
        </p>
      )}

      {node.tags && node.tags.length > 0 && (
        <div className="flex flex-wrap gap-1">
          {node.tags.map((tag) => (
            <Badge key={tag} variant="outline" className="text-[10px] px-1.5 py-0">
              {tag}
            </Badge>
          ))}
        </div>
      )}

      <div className="mt-auto flex items-center justify-between text-[10px] text-muted-foreground">
        <span>{formattedDate}</span>
      </div>
    </div>
  );
}
