import { apiRequest } from "./api";

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  full_name: string;
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: string;
}

export type LoginResponse = AuthResponse;
export type RegisterResponse = AuthResponse;


// ============================================================
// LOGIN
// POST /api/v1/auth/login-json
// ============================================================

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


// ============================================================
// REGISTER
// POST /api/v1/auth/register
// ============================================================

export async function register(
  full_name: string,
  email: string,
  password: string
): Promise<RegisterResponse> {
  const response = await apiRequest<RegisterResponse>(
    "/api/v1/auth/register",
    {
      method: "POST",
      body: JSON.stringify({
        full_name,
        email,
        password,
      }),
    }
  );

  // Backend registration returns a JWT.
  // Store it so the user is authenticated after registration.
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


// ============================================================
// LOGOUT
// ============================================================

export function logout(): void {
  if (typeof window !== "undefined") {
    localStorage.removeItem("access_token");
    localStorage.removeItem("user_id");
  }
}


// ============================================================
// GET ACCESS TOKEN
// ============================================================

export function getAccessToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }

  return localStorage.getItem("access_token");
}


// ============================================================
// CHECK AUTHENTICATION
// ============================================================

export function isAuthenticated(): boolean {
  return !!getAccessToken();
}