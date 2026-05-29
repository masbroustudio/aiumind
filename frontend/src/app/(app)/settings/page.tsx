"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { useAuth } from "@/components/providers/auth-provider";
import { useSettings, useUpdateSettings, useExportData, useDeleteAllData } from "@/hooks/use-settings";
import { useSeedDemo } from "@/hooks/use-nodes";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";

export default function SettingsPage() {
  const { user } = useAuth();
  const router = useRouter();
  const { data: settings, isLoading } = useSettings();
  const updateSettings = useUpdateSettings();
  const exportData = useExportData();
  const deleteAllData = useDeleteAllData();
  const seedDemo = useSeedDemo();

  const [provider, setProvider] = useState("auto");
  const [model, setModel] = useState("");

  useEffect(() => {
    if (settings) {
      setProvider(settings.preferred_provider || "auto");
      setModel(settings.preferred_model || "");
    }
  }, [settings]);

  const handleSavePreferences = () => {
    updateSettings.mutate(
      {
        preferred_provider: provider,
        preferred_model: model || null,
      },
      {
        onSuccess: () => toast.success("Settings saved"),
        onError: () => toast.error("Failed to save settings"),
      }
    );
  };

  const handleExport = () => {
    exportData.mutate(undefined, {
      onSuccess: () => toast.success("Export downloaded"),
      onError: () => toast.error("Export failed"),
    });
  };

  const handleSeedDemo = () => {
    seedDemo.mutate(undefined, {
      onSuccess: () => toast.success("Sample data loaded"),
      onError: () => toast.error("Failed to load sample data"),
    });
  };

  const handleDeleteAll = () => {
    const confirmed = window.confirm(
      "Are you sure? This will permanently delete all your nodes, edges, and chat history."
    );
    if (!confirmed) return;

    deleteAllData.mutate(undefined, {
      onSuccess: () => {
        toast.success("All data deleted");
        router.push("/dashboard");
      },
      onError: () => toast.error("Failed to delete data"),
    });
  };

  if (isLoading) {
    return (
      <div className="mx-auto w-full max-w-2xl space-y-6 p-6">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-40 w-full" />
        <Skeleton className="h-40 w-full" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }

  return (
    <div className="mx-auto w-full max-w-2xl space-y-6 p-6">
      <h1 className="text-2xl font-bold">Settings</h1>

      {/* Profile Section */}
      <Card>
        <CardHeader>
          <CardTitle>Profile</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Email</Label>
            <Input value={user?.email || ""} disabled />
          </div>
          <div className="space-y-2">
            <Label>Name</Label>
            <Input value={user?.name || "Not set"} disabled />
          </div>
        </CardContent>
      </Card>

      {/* AI Preferences Section */}
      <Card>
        <CardHeader>
          <CardTitle>AI Preferences</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="provider">Preferred Provider</Label>
            <Select
              id="provider"
              value={provider}
              onChange={(e) => setProvider(e.target.value)}
            >
              <option value="auto">Auto</option>
              <option value="cerebras">Cerebras</option>
              <option value="groq">Groq</option>
              <option value="gemini">Gemini</option>
            </Select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="model">Preferred Model</Label>
            <Input
              id="model"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              placeholder="Leave empty for provider default"
            />
          </div>
          <Button
            onClick={handleSavePreferences}
            disabled={updateSettings.isPending}
          >
            {updateSettings.isPending ? "Saving..." : "Save Preferences"}
          </Button>
        </CardContent>
      </Card>

      {/* Data Management Section */}
      <Card>
        <CardHeader>
          <CardTitle>Data Management</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex flex-col gap-3 sm:flex-row">
            <Button
              variant="outline"
              onClick={handleExport}
              disabled={exportData.isPending}
            >
              {exportData.isPending ? "Exporting..." : "Export All Data"}
            </Button>
            <Button
              variant="outline"
              onClick={handleSeedDemo}
              disabled={seedDemo.isPending}
            >
              {seedDemo.isPending ? "Loading..." : "Load Sample Data"}
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Danger Zone Section */}
      <Card className="border-red-900/50">
        <CardHeader>
          <CardTitle className="text-red-400">Danger Zone</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="mb-4 text-sm text-muted-foreground">
            This action cannot be undone. It will permanently delete all your nodes,
            edges, and chat history.
          </p>
          <Button
            variant="destructive"
            onClick={handleDeleteAll}
            disabled={deleteAllData.isPending}
          >
            {deleteAllData.isPending ? "Deleting..." : "Delete All My Data"}
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
