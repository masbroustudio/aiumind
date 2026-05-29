"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Plus, Search, Sparkles } from "lucide-react";
import { useNodes, useDeleteNode, useSeedDemo } from "@/hooks/use-nodes";
import { NodeCard } from "@/components/nodes/node-card";
import { NodeFormSheet } from "@/components/nodes/node-form-sheet";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import type { Node, NodeFilters } from "@/lib/nodes";

const NODE_TYPES = [
  { value: "", label: "All Types" },
  { value: "note", label: "Note" },
  { value: "idea", label: "Idea" },
  { value: "research", label: "Research" },
  { value: "meeting", label: "Meeting" },
  { value: "code", label: "Code" },
  { value: "article", label: "Article" },
  { value: "book", label: "Book" },
  { value: "person", label: "Person" },
];

const PAGE_SIZE = 12;

export default function NodesPage() {
  const [searchInput, setSearchInput] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [offset, setOffset] = useState(0);
  const [sheetOpen, setSheetOpen] = useState(false);
  const [editNode, setEditNode] = useState<Node | null>(null);

  // Debounce search input
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    return () => {
      if (timerRef.current) {
        clearTimeout(timerRef.current);
      }
    };
  }, []);

  const handleSearchChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const value = e.target.value;
      setSearchInput(value);
      if (timerRef.current) {
        clearTimeout(timerRef.current);
      }
      timerRef.current = setTimeout(() => {
        setDebouncedSearch(value);
        setOffset(0);
      }, 300);
    },
    []
  );

  const filters: NodeFilters = {
    search: debouncedSearch || undefined,
    type: typeFilter || undefined,
    limit: PAGE_SIZE,
    offset,
  };

  const { data, isLoading } = useNodes(filters);
  const deleteMutation = useDeleteNode();
  const seedMutation = useSeedDemo();

  const handleEdit = (node: Node) => {
    setEditNode(node);
    setSheetOpen(true);
  };

  const handleDelete = (node: Node) => {
    if (confirm(`Delete "${node.title}"?`)) {
      deleteMutation.mutate(node.id);
    }
  };

  const handleCreate = () => {
    setEditNode(null);
    setSheetOpen(true);
  };

  const handleSeed = () => {
    seedMutation.mutate();
  };

  const isEmpty = !isLoading && data && data.items.length === 0 && !debouncedSearch && !typeFilter;

  return (
    <div className="flex flex-1 flex-col gap-6 p-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-foreground">Knowledge Nodes</h1>
        <Button onClick={handleCreate} size="sm">
          <Plus className="size-4" data-icon="inline-start" />
          New Node
        </Button>
      </div>

      {isEmpty ? (
        /* Empty state */
        <div className="flex flex-1 flex-col items-center justify-center gap-4 rounded-xl border border-dashed border-border/50 p-12">
          <div className="flex size-16 items-center justify-center rounded-full bg-muted">
            <Sparkles className="size-8 text-gold" />
          </div>
          <div className="text-center">
            <h2 className="text-lg font-medium text-foreground">No nodes yet</h2>
            <p className="mt-1 text-sm text-muted-foreground">
              Create your first knowledge node or load a sample knowledge base to get started.
            </p>
          </div>
          <div className="flex gap-3">
            <Button onClick={handleCreate} size="sm">
              <Plus className="size-4" data-icon="inline-start" />
              Create Node
            </Button>
            <Button
              onClick={handleSeed}
              variant="outline"
              size="sm"
              disabled={seedMutation.isPending}
            >
              <Sparkles className="size-4" data-icon="inline-start" />
              {seedMutation.isPending ? "Loading..." : "Load Sample Knowledge Base"}
            </Button>
          </div>
        </div>
      ) : (
        <>
          {/* Filters */}
          <div className="flex flex-wrap items-center gap-3">
            <div className="relative flex-1 min-w-[200px] max-w-xs">
              <Search className="absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Search nodes..."
                value={searchInput}
                onChange={handleSearchChange}
                className="pl-9"
              />
            </div>
            <Select
              value={typeFilter}
              onChange={(e) => {
                setTypeFilter(e.target.value);
                setOffset(0);
              }}
              className="w-[140px]"
            >
              {NODE_TYPES.map((t) => (
                <option key={t.value} value={t.value}>
                  {t.label}
                </option>
              ))}
            </Select>
          </div>

          {/* Grid */}
          {isLoading ? (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <Skeleton key={i} className="h-[180px] rounded-xl" />
              ))}
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {data?.items.map((node) => (
                  <NodeCard
                    key={node.id}
                    node={node}
                    onEdit={handleEdit}
                    onDelete={handleDelete}
                  />
                ))}
              </div>

              {/* Pagination */}
              {data && data.has_more && (
                <div className="flex justify-center pt-4">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setOffset((o) => o + PAGE_SIZE)}
                  >
                    Load more
                  </Button>
                </div>
              )}

              {data && data.items.length === 0 && (debouncedSearch || typeFilter) && (
                <div className="flex flex-col items-center justify-center gap-2 py-12">
                  <p className="text-sm text-muted-foreground">No nodes match your filters.</p>
                </div>
              )}
            </>
          )}
        </>
      )}

      {/* Sheet */}
      <NodeFormSheet
        open={sheetOpen}
        onOpenChange={setSheetOpen}
        editNode={editNode}
      />
    </div>
  );
}
