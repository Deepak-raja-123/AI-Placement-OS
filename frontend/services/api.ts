import { useStore } from "@/store/authStore";

export class ApiError extends Error {
  status: number;
  body: unknown;

  constructor(status: number, message: string, body: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.body = body;
  }
}

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

const PUBLIC_AUTH_ENDPOINTS = [
  "/api/v1/auth/login",
  "/api/v1/auth/login-json",
  "/api/v1/auth/register",
];

function isPublicAuthEndpoint(endpoint: string): boolean {
  return PUBLIC_AUTH_ENDPOINTS.some(
    (path) => endpoint === path || endpoint.startsWith(`${path}?`)
  );
}

function handleUnauthorizedResponse(): void {
  if (typeof window === "undefined") {
    return;
  }

  localStorage.removeItem("access_token");
  localStorage.removeItem("user_id");
  useStore.getState().clearAuth();

  if (window.location.pathname !== "/login") {
    window.location.replace("/login");
  }
}

export async function apiRequest<T>(
  endpoint: string,
  options: RequestInit & { redirectOnUnauthorized?: boolean } = {}
): Promise<T> {
  const { redirectOnUnauthorized = true, ...requestInit } = options;
  const isPublicAuthRequest = isPublicAuthEndpoint(endpoint);

  const storedToken =
    typeof window !== "undefined"
      ? localStorage.getItem("access_token")
      : null;
  const accessToken = storedToken
    ?.trim()
    .replace(/^Bearer\s+/i, "") || null;

  const headers = new Headers(requestInit.headers);

  if (!(requestInit.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  headers.set("Accept", "application/json");

  if (!isPublicAuthRequest && accessToken) {
    headers.set("Authorization", `Bearer ${accessToken}`);
  } else {
    headers.delete("Authorization");
  }

  const url = `${API_URL}${endpoint}`;

  const requestOptions: RequestInit = {
    ...requestInit,
    headers,
  };

  try {
    const response = await fetch(url, requestOptions);

    const responseBody = await response.text();

    if (
      response.status === 401 &&
      !isPublicAuthRequest &&
      redirectOnUnauthorized
    ) {
      handleUnauthorizedResponse();
    }

    if (!response.ok) {
      let body: unknown = responseBody;
      try {
        body = responseBody ? JSON.parse(responseBody) : null;
      } catch {
        // Preserve the raw body when the server did not return JSON.
      }
      const message =
        typeof body === "object" && body !== null && "error" in body
          ? String((body as { error?: { message?: string } }).error?.message || response.statusText)
          : responseBody || response.statusText;
      throw new ApiError(response.status, message, body);
    }

    if (!responseBody) {
      return undefined as T;
    }

    const contentType = response.headers.get("content-type") || "";
    if (!contentType.toLowerCase().includes("application/json")) {
      throw new Error(
        `Expected a JSON response from ${url}, received ${contentType || "an unknown content type"}.`
      );
    }

    try {
      return JSON.parse(responseBody) as T;
    } catch (parseError) {
      throw new Error(
        `Invalid JSON response from ${url}: ${parseError instanceof Error ? parseError.message : String(parseError)}`
      );
    }
  } catch (error) {
    throw error;
  }
}