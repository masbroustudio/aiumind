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

export async function exportData(): Promise<Record<string, unknown>> {
  return apiFetch<Record<string, unknown>>("/users/me/export");
}

export async function deleteAllData(): Promise<void> {
  return apiFetch<void>("/users/me/data", { method: "DELETE" });
}
