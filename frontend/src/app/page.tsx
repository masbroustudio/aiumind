"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";

function HealthStatus() {
  const [status, setStatus] = useState<"loading" | "connected" | "disconnected">("loading");

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const baseUrl =
          process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";
        const res = await fetch(`${baseUrl}/health`, {
          method: "GET",
          cache: "no-store",
        });
        if (res.ok) {
          setStatus("connected");
        } else {
          setStatus("disconnected");
        }
      } catch {
        setStatus("disconnected");
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex items-center gap-2 rounded-lg border border-border bg-card px-4 py-2">
      <span
        className={`inline-block h-2.5 w-2.5 rounded-full ${
          status === "connected"
            ? "bg-success shadow-[0_0_6px_rgba(16,185,129,0.6)]"
            : status === "disconnected"
              ? "bg-danger shadow-[0_0_6px_rgba(239,68,68,0.6)]"
              : "bg-muted-foreground animate-pulse"
        }`}
      />
      <span className="text-sm text-muted-foreground">
        {status === "connected"
          ? "Backend Connected"
          : status === "disconnected"
            ? "Backend Disconnected"
            : "Checking..."}
      </span>
    </div>
  );
}

export default function Home() {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-8 px-4">
      <div className="flex flex-col items-center gap-4 text-center">
        <h1 className="text-5xl font-bold tracking-tight">
          <span className="text-gold">aiumind</span>
        </h1>
        <p className="text-lg text-muted-foreground">
          Connect ideas. Discover insights.
        </p>
      </div>
      <HealthStatus />
      <Link href="/login">
        <Button className="h-9 gap-2 px-4">
          Get Started
          <ArrowRight className="size-4" />
        </Button>
      </Link>
    </div>
  );
}
