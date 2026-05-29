import { apiFetch } from "./api-client";

export interface User {
  id: string;
  email: string;
  name: string | null;
  avatar_url: string | null;
  role: string;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export async function apiRegister(
  email: string,
  password: string,
  name?: string
): Promise<User> {
  return apiFetch<User>("/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, password, name: name || undefined }),
  });
}

export async function apiLogin(
  email: string,
  password: string
): Promise<User> {
  return apiFetch<User>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export async function apiLogout(): Promise<void> {
  return apiFetch<void>("/auth/logout", {
    method: "POST",
  });
}

export async function apiGetMe(): Promise<User> {
  return apiFetch<User>("/auth/me", {
    method: "GET",
  });
}
