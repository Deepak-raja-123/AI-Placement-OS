import { apiRequest } from "./api";

export interface Notification {
  id: string;
  user_id: string;
  title: string;
  message: string;
  type: string;
  is_read: boolean;
  created_at: string;
}

export interface NotificationsResponse {
  notifications: Notification[];
  unread_count: number;
}

export function getNotifications(): Promise<NotificationsResponse> {
  return apiRequest<NotificationsResponse>("/api/v1/notifications/");
}

export function markNotificationRead(id: string): Promise<Notification> {
  return apiRequest<Notification>(`/api/v1/notifications/${id}/read`, {
    method: "PATCH",
  });
}

export function markAllNotificationsRead(): Promise<{ success: boolean; message: string }> {
  return apiRequest("/api/v1/notifications/read-all", {
    method: "PATCH",
  });
}

export function deleteNotification(id: string): Promise<void> {
  return apiRequest<void>(`/api/v1/notifications/${id}`, {
    method: "DELETE",
  });
}
