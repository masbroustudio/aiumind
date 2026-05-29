"use client";

import { useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import { ArrowLeft, Plus, Trash2, Link as LinkIcon, Sparkles, Loader2 } from "lucide-react";
import { useNode } from "@/hooks/use-nodes";
import { useEdges, useCreateEdge, useDeleteEdge } from "@/hooks/use-edges";
import { useNodes } from "@/hooks/use-nodes";
import { NodeBadge } from "@/components/nodes/node-badge";
import { NodeSuggestions } from "@/components/nodes/node-suggestions";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { streamSummarize } from "@/lib/ai";
import Link from "next/link";

export default function NodeDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;

  const { data: node, isLoading: nodeLoading } = useNode(id);
  const { data: edgesData, isLoading: edgesLoading } = useEdges(id);
  const { data: allNodes } = useNodes({ limit: 100 });

  const createEdgeMutation = useCreateEdge();
  const deleteEdgeMutation = useDeleteEdge();

  const [showAddEdge, setShowAddEdge] = useState(false);
  const [targetId, setTargetId] = useState("");
  const [relation, setRelation] = useState("related");

  // Summarize state
  const [summaryText, setSummaryText] = useState("");
  const [isSummarizing, setIsSummarizing] = useState(false);
  const [summaryMeta, setSummaryMeta] = useState<Record<string, unknown> | null>(null);

  const handleSummarize = useCallback(async () => {
    if (!node?.content) return;
    setSummaryText("");
    setSummaryMeta(null);
    setIsSummarizing(true);
    try {
      await streamSummarize(
        { content: node.content },
        (delta) => setSummaryText((prev) => prev + delta),
        (meta) => setSummaryMeta(meta)
      );
    } catch {
      setSummaryText("Failed to generate summary. Please try again.");
    } finally {
      setIsSummarizing(false);
    }
  }, [node?.content]);

  const handleAddEdge = async () => {
    if (!targetId) return;
    await createEdgeMutation.mutateAsync({
      source_id: id,
      target_id: targetId,
      relation: relation || "related",
    });
    setShowAddEdge(false);
    setTargetId("");
    setRelation("related");
  };

  const handleDeleteEdge = (edgeId: string) => {
    deleteEdgeMutation.mutate(edgeId);
  };

  if (nodeLoading) {
    return (
      <div className="flex flex-1 flex-col gap-6 p-6">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-4 w-24" />
        <Skeleton className="h-32 w-full" />
      </div>
    );
  }

  if (!node) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-4 p-6">
        <p className="text-muted-foreground">Node not found</p>
        <Button variant="outline" size="sm" onClick={() => router.push("/nodes")}>
          Back to Nodes
        </Button>
      </div>
    );
  }

  const formattedCreated = new Date(node.created_at).toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
  const formattedUpdated = new Date(node.updated_at).toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });

  // Build list of connected nodes from edges
  const connectedNodes = edgesData?.items.map((edge) => {
    const connectedId = edge.source_id === id ? edge.target_id : edge.source_id;
    const connectedNode = allNodes?.items.find((n) => n.id === connectedId);
    return {
      edgeId: edge.id,
      nodeId: connectedId,
      nodeTitle: connectedNode?.title || connectedId.slice(0, 8) + "...",
      nodeType: connectedNode?.node_type || "note",
      relation: edge.relation,
    };
  });

  // Available nodes for edge creation (excluding current node and already connected)
  const connectedIds = new Set(connectedNodes?.map((c) => c.nodeId) || []);
  const availableNodes = allNodes?.items.filter(
    (n) => n.id !== id && !connectedIds.has(n.id)
  );

  return (
    <div className="flex flex-1 flex-col gap-6 p-6 max-w-3xl">
      {/* Back nav */}
      <button
        onClick={() => router.push("/nodes")}
        className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground transition-colors w-fit"
      >
        <ArrowLeft className="size-4" />
        Back to Nodes
      </button>

      {/* Header */}
      <div className="flex flex-col gap-3">
        <h1 className="text-2xl font-bold text-foreground">{node.title}</h1>
        <div className="flex items-center gap-3">
          <NodeBadge nodeType={node.node_type} />
          {node.tags &&
            node.tags.map((tag) => (
              <Badge key={tag} variant="outline">
                {tag}
              </Badge>
            ))}
        </div>
      </div>

      {/* Content */}
      {node.content && (
        <div className="rounded-lg border border-border/50 bg-card p-4">
          <p className="whitespace-pre-wrap text-sm text-foreground/90">{node.content}</p>
        </div>
      )}

      {/* Summarize */}
      <div className="flex flex-col gap-3">
        <Button
          variant="outline"
          size="sm"
          onClick={handleSummarize}
          disabled={!node.content || isSummarizing}
          className="w-fit"
        >
          {isSummarizing ? (
            <Loader2 className="size-4 animate-spin" data-icon="inline-start" />
          ) : (
            <Sparkles className="size-4" data-icon="inline-start" />
          )}
          {isSummarizing ? "Summarizing..." : "Summarize"}
        </Button>

        {(summaryText || isSummarizing) && (
          <Card size="sm">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-sm">
                <Sparkles className="size-3.5 text-gold" />
                AI Summary
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="whitespace-pre-wrap text-sm text-foreground/90">
                {summaryText}
                {isSummarizing && <span className="animate-pulse">|</span>}
              </p>
              {summaryMeta && (
                <p className="mt-2 text-xs text-muted-foreground">
                  Provider: {String(summaryMeta.provider || "unknown")}
                </p>
              )}
            </CardContent>
          </Card>
        )}
      </div>

      {/* Meta */}
      <div className="flex flex-col gap-1 text-xs text-muted-foreground">
        <span>Created: {formattedCreated}</span>
        <span>Updated: {formattedUpdated}</span>
      </div>

      {/* Edges / Connections */}
      <div className="flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-foreground flex items-center gap-2">
            <LinkIcon className="size-4" />
            Connections
          </h2>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowAddEdge(!showAddEdge)}
          >
            <Plus className="size-4" data-icon="inline-start" />
            Add Connection
          </Button>
        </div>

        {/* Add edge form */}
        {showAddEdge && (
          <div className="flex flex-wrap items-end gap-3 rounded-lg border border-border/50 bg-card p-4">
            <div className="flex flex-col gap-1 flex-1 min-w-[150px]">
              <label className="text-xs text-muted-foreground">Target Node</label>
              <Select
                value={targetId}
                onChange={(e) => setTargetId(e.target.value)}
              >
                <option value="">Select a node...</option>
                {availableNodes?.map((n) => (
                  <option key={n.id} value={n.id}>
                    {n.title}
                  </option>
                ))}
              </Select>
            </div>
            <div className="flex flex-col gap-1 w-[140px]">
              <label className="text-xs text-muted-foreground">Relation</label>
              <Input
                value={relation}
                onChange={(e) => setRelation(e.target.value)}
                placeholder="related"
              />
            </div>
            <Button
              size="sm"
              onClick={handleAddEdge}
              disabled={!targetId || createEdgeMutation.isPending}
            >
              {createEdgeMutation.isPending ? "Adding..." : "Add"}
            </Button>
          </div>
        )}

        {/* Edges list */}
        {edgesLoading ? (
          <div className="flex flex-col gap-2">
            <Skeleton className="h-10 w-full" />
            <Skeleton className="h-10 w-full" />
          </div>
        ) : connectedNodes && connectedNodes.length > 0 ? (
          <div className="flex flex-col gap-2">
            {connectedNodes.map((conn) => (
              <div
                key={conn.edgeId}
                className="flex items-center justify-between rounded-lg border border-border/50 bg-card px-4 py-2"
              >
                <div className="flex items-center gap-3">
                  <NodeBadge nodeType={conn.nodeType} showLabel={false} />
                  <Link
                    href={`/nodes/${conn.nodeId}`}
                    className="text-sm font-medium text-foreground hover:text-gold transition-colors"
                  >
                    {conn.nodeTitle}
                  </Link>
                  <span className="text-xs text-muted-foreground">
                    {conn.relation}
                  </span>
                </div>
                <button
                  onClick={() => handleDeleteEdge(conn.edgeId)}
                  className="rounded p-1 text-muted-foreground hover:text-destructive hover:bg-destructive/10"
                >
                  <Trash2 className="size-3.5" />
                </button>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">No connections yet.</p>
        )}
      </div>

      {/* Similar Nodes */}
      <NodeSuggestions nodeId={id} />
    </div>
  );
}
