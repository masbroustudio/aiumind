"use client";

import Link from "next/link";
import { NodeBadge } from "@/components/nodes/node-badge";
import { Badge } from "@/components/ui/badge";
import type { SearchResult } from "@/lib/search";

interface SearchResultCardProps {
  result: SearchResult;
}

function getMatchedLabel(matched: string) {
  if (matched === "semantic+lexical" || matched === "lexical+semantic") {
    return "both";
  }
  return matched;
}

function getMatchedColor(matched: string) {
  if (matched === "semantic+lexical" || matched === "lexical+semantic") {
    return "bg-purple-400/10 text-purple-400";
  }
  if (matched === "semantic") {
    return "bg-blue-400/10 text-blue-400";
  }
  return "bg-green-400/10 text-green-400";
}

export function SearchResultCard({ result }: SearchResultCardProps) {
  const { node, score, matched, snippet } = result;
  const percentage = Math.round(score * 100);

  return (
    <div className="group relative flex flex-col gap-3 rounded-xl border border-border/50 bg-card p-4 transition-colors hover:border-border">
      <div className="flex items-start justify-between gap-2">
        <Link href={`/nodes/${node.id}`} className="flex-1 min-w-0">
          <h3 className="truncate text-sm font-medium text-foreground group-hover:text-gold transition-colors">
            {node.title}
          </h3>
        </Link>
        <span className="shrink-0 text-xs font-medium text-muted-foreground">
          {percentage}%
        </span>
      </div>

      <div className="flex items-center gap-2">
        <NodeBadge nodeType={node.node_type} />
        <Badge
          variant="outline"
          className={`text-[10px] px-1.5 py-0 border-0 ${getMatchedColor(matched)}`}
        >
          {getMatchedLabel(matched)}
        </Badge>
      </div>

      {/* Score bar */}
      <div className="h-1 w-full rounded-full bg-muted overflow-hidden">
        <div
          className="h-full rounded-full bg-gold transition-all"
          style={{ width: `${percentage}%` }}
        />
      </div>

      {snippet && (
        <p className="line-clamp-3 text-xs text-muted-foreground">{snippet}</p>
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
    </div>
  );
}
