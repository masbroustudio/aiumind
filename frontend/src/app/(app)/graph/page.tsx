"use client";

import { useState, useRef, useEffect, useMemo, useCallback } from "react";
import { useRouter } from "next/navigation";
import dynamic from "next/dynamic";
import Link from "next/link";
import { Search, Network, Plus, Database } from "lucide-react";
import { useGraph } from "@/hooks/use-graph";
import { useSeedDemo } from "@/hooks/use-nodes";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";

const ForceGraph2D = dynamic(() => import("react-force-graph-2d"), {
  ssr: false,
});

const TYPE_COLORS: Record<string, string> = {
  note: "#f59e0b",
  idea: "#a855f7",
  research: "#4ade80",
  meeting: "#fb923c",
  code: "#f59e0b",
  article: "#22d3ee",
  book: "#fb7185",
  person: "#a855f7",
};

function getNodeColor(type: string): string {
  return TYPE_COLORS[type] || "#6b7280";
}

function GraphSkeleton() {
  return (
    <div className="flex flex-1">
      <div className="w-56 shrink-0 border-r border-border/50 p-4">
        <Skeleton className="mb-4 h-8 w-full" />
        <Skeleton className="mb-2 h-4 w-24" />
        {Array.from({ length: 6 }).map((_, i) => (
          <Skeleton key={i} className="mb-2 h-5 w-full" />
        ))}
      </div>
      <div className="flex-1">
        <Skeleton className="h-full w-full" />
      </div>
    </div>
  );
}

function EmptyState() {
  const { mutate: seedDemo, isPending } = useSeedDemo();

  return (
    <div className="flex flex-1 items-center justify-center">
      <div className="flex flex-col items-center gap-4 text-center">
        <Network className="size-16 text-muted-foreground/50" />
        <h2 className="text-xl font-semibold">Your graph is empty</h2>
        <p className="max-w-sm text-sm text-muted-foreground">
          Create your first node or load sample data to see your knowledge graph
          come to life.
        </p>
        <div className="flex gap-3">
          <Link
            href="/nodes"
            className="inline-flex items-center gap-2 rounded-lg bg-gold px-4 py-2 text-sm font-medium text-black transition-opacity hover:opacity-90"
          >
            <Plus className="size-4" />
            Create Node
          </Link>
          <button
            onClick={() => seedDemo()}
            disabled={isPending}
            className="inline-flex items-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-medium text-muted-foreground transition-colors hover:bg-muted/50 disabled:opacity-50"
          >
            <Database className="size-4" />
            {isPending ? "Loading..." : "Load Demo Data"}
          </button>
        </div>
      </div>
    </div>
  );
}

export default function GraphPage() {
  const router = useRouter();
  const { data, isLoading } = useGraph();
  const containerRef = useRef<HTMLDivElement>(null);
  const [dimensions, setDimensions] = useState({ width: 800, height: 600 });
  const [searchQuery, setSearchQuery] = useState("");
  const [activeTypes, setActiveTypes] = useState<Set<string>>(new Set());
  const [initialized, setInitialized] = useState(false);

  // Determine all unique node types from data
  const allTypes = useMemo(() => {
    if (!data) return [];
    const types = new Set(data.nodes.map((n) => n.type));
    return Array.from(types).sort();
  }, [data]);

  // Initialize activeTypes when data loads
  useEffect(() => {
    if (allTypes.length > 0 && !initialized) {
      setActiveTypes(new Set(allTypes));
      setInitialized(true);
    }
  }, [allTypes, initialized]);

  // Measure container dimensions
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const observer = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const { width, height } = entry.contentRect;
        setDimensions({ width: Math.floor(width), height: Math.floor(height) });
      }
    });

    observer.observe(container);
    return () => observer.disconnect();
  }, []);

  // Filter graph data based on active types and search
  const filteredGraphData = useMemo(() => {
    if (!data) return { nodes: [], links: [] };

    const visibleNodes = data.nodes.filter((node) => {
      if (!activeTypes.has(node.type)) return false;
      if (searchQuery) {
        return node.label.toLowerCase().includes(searchQuery.toLowerCase());
      }
      return true;
    });

    const visibleNodeIds = new Set(visibleNodes.map((n) => n.id));

    const visibleLinks = data.edges
      .filter(
        (edge) =>
          visibleNodeIds.has(edge.source) && visibleNodeIds.has(edge.target)
      )
      .map((edge) => ({
        source: edge.source,
        target: edge.target,
        relation: edge.relation,
      }));

    const nodes = visibleNodes.map((node) => ({
      id: node.id,
      label: node.label,
      type: node.type,
      degree: node.degree,
      color: getNodeColor(node.type),
      val: 2 + node.degree * 1.5,
    }));

    return { nodes, links: visibleLinks };
  }, [data, activeTypes, searchQuery]);

  const handleNodeClick = useCallback(
    (node: { id?: string | number; [key: string]: unknown }) => {
      if (node.id) {
        router.push(`/nodes/${node.id}`);
      }
    },
    [router]
  );

  const handleNodeLabel = useCallback((node: { id?: string | number; [key: string]: unknown }) => {
    const label = (node as { label?: string }).label || "";
    const type = (node as { type?: string }).type || "";
    return `${label} (${type})`;
  }, []);

  const handleTypeToggle = (type: string) => {
    setActiveTypes((prev) => {
      const next = new Set(prev);
      if (next.has(type)) {
        next.delete(type);
      } else {
        next.add(type);
      }
      return next;
    });
  };

  if (isLoading) {
    return <GraphSkeleton />;
  }

  if (!data || data.nodes.length === 0) {
    return <EmptyState />;
  }

  return (
    <div className="flex flex-1 overflow-hidden">
      {/* Side panel */}
      <aside className="w-56 shrink-0 overflow-y-auto border-r border-border/50 bg-background p-4">
        {/* Search */}
        <div className="mb-4">
          <div className="relative">
            <Search className="absolute left-2 top-1/2 size-3.5 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search nodes..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-7 text-xs"
            />
          </div>
        </div>

        {/* Type filters */}
        <div>
          <h3 className="mb-2 text-xs font-medium uppercase tracking-wide text-muted-foreground">
            Node Types
          </h3>
          <div className="flex flex-col gap-1.5">
            {allTypes.map((type) => (
              <label
                key={type}
                className="flex cursor-pointer items-center gap-2 rounded-md px-2 py-1 text-sm transition-colors hover:bg-muted/50"
              >
                <input
                  type="checkbox"
                  checked={activeTypes.has(type)}
                  onChange={() => handleTypeToggle(type)}
                  className="size-3.5 rounded border-border accent-gold"
                />
                <span
                  className="inline-block size-2.5 rounded-full"
                  style={{ backgroundColor: getNodeColor(type) }}
                />
                <span className="capitalize">{type}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Stats */}
        <div className="mt-4 rounded-lg border border-border/50 p-3">
          <p className="text-xs text-muted-foreground">
            Showing {filteredGraphData.nodes.length} of {data.nodes.length} nodes
          </p>
          <p className="text-xs text-muted-foreground">
            {filteredGraphData.links.length} connections
          </p>
        </div>
      </aside>

      {/* Graph container */}
      <div ref={containerRef} className="relative flex-1 bg-[#09090b]">
        <ForceGraph2D
          graphData={filteredGraphData}
          width={dimensions.width}
          height={dimensions.height}
          backgroundColor="#09090b"
          nodeColor="color"
          nodeVal="val"
          nodeRelSize={4}
          nodeLabel={handleNodeLabel}
          linkColor={() => "rgba(255,255,255,0.15)"}
          linkWidth={1}
          onNodeClick={handleNodeClick}
          cooldownTicks={100}
          d3AlphaDecay={0.02}
          d3VelocityDecay={0.3}
        />
      </div>
    </div>
  );
}
