import { apiRequest } from "./api";

export interface UserSettings {
  user_id: string;
  email_notifications: boolean;
  interview_reminders: boolean;
  job_alerts: boolean;
  study_reminders: boolean;
  community_visibility: boolean;
  theme: 'dark' | 'light' | 'system';
  updated_at: string;
}

export type SettingsPatch = Partial<Omit<UserSettings, "user_id" | "updated_at">>;

export function getSettings(): Promise<UserSettings> {
  return apiRequest<UserSettings>("/api/v1/settings/");
}

export function updateSettings(patch: SettingsPatch): Promise<UserSettings> {
  return apiRequest<UserSettings>("/api/v1/settings/", {
    method: "PATCH",
    body: JSON.stringify(patch),
  });
}
