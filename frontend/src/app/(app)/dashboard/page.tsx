"use client";

import { useAuth } from "@/components/providers/auth-provider";
import { useProviders } from "@/hooks/use-ai";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const { data: providersData, isLoading, isError } = useProviders();

  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-6 p-8">
      <h1 className="text-3xl font-bold text-gold">
        Welcome, {user?.name || user?.email}
      </h1>
      <p className="text-muted-foreground">Your dashboard will appear here.</p>

      {/* Provider Status */}
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle>AI Providers</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex flex-col gap-2">
              <Skeleton className="h-6 w-full" />
              <Skeleton className="h-6 w-full" />
              <Skeleton className="h-6 w-full" />
            </div>
          ) : isError ? (
            <p className="text-sm text-muted-foreground">
              Unable to load provider status.
            </p>
          ) : providersData?.providers && providersData.providers.length > 0 ? (
            <div className="flex flex-col gap-2">
              {providersData.providers.map((provider) => (
                <div
                  key={provider.name}
                  className="flex items-center justify-between rounded-lg border border-border/50 px-3 py-2"
                >
                  <div className="flex items-center gap-2">
                    <span
                      className={`inline-block size-2.5 rounded-full ${
                        provider.healthy ? "bg-green-500" : "bg-red-500"
                      }`}
                    />
                    <span className="text-sm font-medium capitalize">
                      {provider.name}
                    </span>
                  </div>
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

      <button
        onClick={() => logout()}
        className="mt-4 text-sm text-muted-foreground hover:text-foreground"
      >
        Sign out
      </button>
    </div>
  );
}
