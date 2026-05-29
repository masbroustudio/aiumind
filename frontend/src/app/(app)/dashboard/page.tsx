"use client";

import { useAuth } from "@/components/providers/auth-provider";

export default function DashboardPage() {
  const { user, logout } = useAuth();

  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-4 p-8">
      <h1 className="text-3xl font-bold text-gold">
        Welcome, {user?.name || user?.email}
      </h1>
      <p className="text-muted-foreground">Your dashboard will appear here.</p>
      <button
        onClick={() => logout()}
        className="mt-4 text-sm text-muted-foreground hover:text-foreground"
      >
        Sign out
      </button>
    </div>
  );
}
