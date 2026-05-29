import { apiFetch } from "./api-client";

export interface UserSettings {
  preferred_provider: string;
  preferred_model: string | null;
  theme: string;
}

export interface UserSettingsUpdate {
  preferred_provider?: string;
  preferred_model?: string | null;
  theme?: string;
}

export async function fetchSettings(): Promise<UserSettings> {
  return apiFetch<UserSettings>("/users/me/settings");
}

export async function updateSettings(data: UserSettingsUpdate): Promise<UserSettings> {
  return apiFetch<UserSettings>("/users/me/settings", {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function exportData(): Promise<Blob> {
  const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";
  const res = await fetch(`${API_BASE}/users/me/export`, { credentials: "include" });
  if (!res.ok) throw new Error("Export failed");
  return res.blob();
}

export async function deleteAllData(): Promise<void> {
  return apiFetch<void>("/users/me/data", { method: "DELETE" });
}
