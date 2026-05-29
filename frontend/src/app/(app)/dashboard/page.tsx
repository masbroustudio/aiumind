"use client";

import Link from "next/link";
import { Brain, GitBranch, Link as LinkIcon, Plus, Search, Network, MessageSquare } from "lucide-react";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";
import { useAuth } from "@/components/providers/auth-provider";
import { useProviders } from "@/hooks/use-ai";
import { useDashboardStats } from "@/hooks/use-dashboard";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { NodeBadge, NODE_TYPE_CONFIG } from "@/components/nodes/node-badge";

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

function getTypeColor(type: string): string {
  return TYPE_COLORS[type] || "#6b7280";
}

function relativeTime(dateStr: string): string {
  const now = new Date();
  const date = new Date(dateStr);
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  if (diffMins < 1) return "just now";
  if (diffMins < 60) return `${diffMins}m ago`;
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours}h ago`;
  const diffDays = Math.floor(diffHours / 24);
  if (diffDays === 1) return "1 day ago";
  return `${diffDays} days ago`;
}

function DashboardSkeleton() {
  return (
    <div className="flex flex-1 flex-col gap-6 p-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Card key={i}>
            <CardHeader>
              <Skeleton className="h-4 w-24" />
            </CardHeader>
            <CardContent>
              <Skeleton className="h-8 w-16" />
            </CardContent>
          </Card>
        ))}
      </div>
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <Skeleton className="h-4 w-32" />
          </CardHeader>
          <CardContent>
            <Skeleton className="mx-auto h-48 w-48 rounded-full" />
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <Skeleton className="h-4 w-32" />
          </CardHeader>
          <CardContent className="flex flex-col gap-3">
            {Array.from({ length: 5 }).map((_, i) => (
              <Skeleton key={i} className="h-10 w-full" />
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { user } = useAuth();
  const { data: stats, isLoading } = useDashboardStats();
  const { data: providersData, isLoading: providersLoading, isError: providersError } = useProviders();

  if (isLoading) {
    return <DashboardSkeleton />;
  }

  const chartData = stats
    ? Object.entries(stats.type_distribution).map(([name, value]) => ({
        name,
        value,
      }))
    : [];

  return (
    <div className="flex flex-1 flex-col gap-6 p-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold">
          Welcome back, {user?.name || user?.email}
        </h1>
        <p className="text-sm text-muted-foreground">
          Here is an overview of your knowledge graph.
        </p>
      </div>

      {/* Metric cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm font-medium text-muted-foreground">
              <Brain className="size-4" />
              Total Nodes
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">{stats?.total_nodes ?? 0}</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm font-medium text-muted-foreground">
              <GitBranch className="size-4" />
              Connections
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">{stats?.total_edges ?? 0}</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm font-medium text-muted-foreground">
              <LinkIcon className="size-4" />
              Avg Links
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">
              {stats?.avg_links != null ? stats.avg_links.toFixed(1) : "0"}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-sm font-medium text-muted-foreground">
              Most Common Type
            </CardTitle>
          </CardHeader>
          <CardContent>
            {stats?.most_common_type ? (
              <NodeBadge nodeType={stats.most_common_type} className="text-base" />
            ) : (
              <p className="text-sm text-muted-foreground">None</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Charts and recent nodes */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Distribution donut chart */}
        <Card>
          <CardHeader>
            <CardTitle>Type Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            {chartData.length > 0 ? (
              <div className="flex flex-col items-center gap-4">
                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie
                      data={chartData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={90}
                      dataKey="value"
                      nameKey="name"
                      strokeWidth={2}
                      stroke="hsl(var(--background))"
                    >
                      {chartData.map((entry) => (
                        <Cell
                          key={entry.name}
                          fill={getTypeColor(entry.name)}
                        />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "hsl(var(--card))",
                        border: "1px solid hsl(var(--border))",
                        borderRadius: "8px",
                        color: "hsl(var(--foreground))",
                      }}
                    />
                  </PieChart>
                </ResponsiveContainer>
                {/* Legend */}
                <div className="flex flex-wrap justify-center gap-3">
                  {chartData.map((entry) => (
                    <div key={entry.name} className="flex items-center gap-1.5">
                      <span
                        className="inline-block size-3 rounded-sm"
                        style={{ backgroundColor: getTypeColor(entry.name) }}
                      />
                      <span className="text-xs capitalize text-muted-foreground">
                        {entry.name} ({entry.value})
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <p className="py-8 text-center text-sm text-muted-foreground">
                No nodes yet. Create some to see the distribution.
              </p>
            )}
          </CardContent>
        </Card>

        {/* Recent nodes */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Nodes</CardTitle>
          </CardHeader>
          <CardContent>
            {stats?.recent_nodes && stats.recent_nodes.length > 0 ? (
              <div className="flex flex-col gap-2">
                {stats.recent_nodes.map((node) => (
                  <div
                    key={node.id}
                    className="flex items-center justify-between rounded-lg border border-border/50 px-3 py-2"
                  >
                    <div className="flex items-center gap-2">
                      <NodeBadge nodeType={node.node_type} showLabel={false} />
                      <span className="text-sm font-medium truncate max-w-[180px]">
                        {node.title}
                      </span>
                    </div>
                    <span className="text-xs text-muted-foreground whitespace-nowrap">
                      {relativeTime(node.created_at)}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="py-8 text-center text-sm text-muted-foreground">
                No nodes created yet.
              </p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Quick actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <Link
              href="/nodes"
              className="flex flex-col items-center gap-2 rounded-lg border border-border/50 p-4 transition-colors hover:bg-muted/50"
            >
              <Plus className="size-5 text-muted-foreground" />
              <span className="text-sm font-medium">New Node</span>
            </Link>
            <Link
              href="/search"
              className="flex flex-col items-center gap-2 rounded-lg border border-border/50 p-4 transition-colors hover:bg-muted/50"
            >
              <Search className="size-5 text-muted-foreground" />
              <span className="text-sm font-medium">Search</span>
            </Link>
            <Link
              href="/graph"
              className="flex flex-col items-center gap-2 rounded-lg border border-border/50 p-4 transition-colors hover:bg-muted/50"
            >
              <Network className="size-5 text-muted-foreground" />
              <span className="text-sm font-medium">Open Graph</span>
            </Link>
            <Link
              href="/chat"
              className="flex flex-col items-center gap-2 rounded-lg border border-border/50 p-4 transition-colors hover:bg-muted/50"
            >
              <MessageSquare className="size-5 text-muted-foreground" />
              <span className="text-sm font-medium">AI Chat</span>
            </Link>
          </div>
        </CardContent>
      </Card>

      {/* AI Provider Status */}
      <Card>
        <CardHeader>
          <CardTitle>AI Providers</CardTitle>
        </CardHeader>
        <CardContent>
          {providersLoading ? (
            <div className="flex flex-col gap-2">
              <Skeleton className="h-6 w-full" />
              <Skeleton className="h-6 w-full" />
            </div>
          ) : providersError ? (
            <p className="text-sm text-muted-foreground">
              Unable to load provider status.
            </p>
          ) : providersData?.providers && providersData.providers.length > 0 ? (
            <div className="flex flex-wrap gap-2">
              {providersData.providers.map((provider) => (
                <div
                  key={provider.name}
                  className="flex items-center gap-2 rounded-full border border-border/50 px-3 py-1.5"
                >
                  <span
                    className={`inline-block size-2 rounded-full ${
                      provider.healthy ? "bg-green-500" : "bg-red-500"
                    }`}
                  />
                  <span className="text-sm font-medium capitalize">
                    {provider.name}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {provider.model}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">
              No providers configured.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
