import { apiRequest } from "./api";

export interface UserMe {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  xp: number;
  coins: number;
  streak_days: number;
  created_at: string;
}

export interface UserUpdate {
  full_name?: string;
}

export function getMe(): Promise<UserMe> {
  return apiRequest<UserMe>("/api/v1/users/me");
}

export function updateMe(patch: UserUpdate): Promise<UserMe> {
  return apiRequest<UserMe>("/api/v1/users/me", {
    method: "PATCH",
    body: JSON.stringify(patch),
  });
}
