import { apiRequest } from "./api";

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user_id: string;
}

export async function login(
  email: string,
  password: string
): Promise<LoginResponse> {
  const response = await apiRequest<LoginResponse>(
    "/api/v1/auth/login-json",
    {
      method: "POST",
      body: JSON.stringify({
        email,
        password,
      }),
    }
  );

  // Store authentication information
  if (typeof window !== "undefined") {
    localStorage.setItem(
      "access_token",
      response.access_token
    );

    localStorage.setItem(
      "user_id",
      response.user_id
    );
  }

  return response;
}

export function logout(): void {
  if (typeof window !== "undefined") {
    localStorage.removeItem("access_token");
    localStorage.removeItem("user_id");
  }
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }

  return localStorage.getItem("access_token");
}

export function isAuthenticated(): boolean {
  return !!getAccessToken();
}