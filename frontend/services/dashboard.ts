// services/dashboard.ts
import { apiRequest } from "./api";

// =====================================================
// Types — mirrors backend DashboardSummaryResponse
// =====================================================

export interface DashboardTask {
  id: string;
  title: string;
  category: string;
  duration_minutes: number;
  completed: boolean;
  xp_reward: number;
}

export interface DashboardData {
  user_name: string;
  dream_company: string;
  dream_package: string;
  streak_days: number;
  xp: number;
  coins: number;
  overall_readiness: number;
  breakdown: {
    coding?: number;
    communication?: number;
    resume?: number;
    technical?: number;
    projects?: number;
    github?: number;
    linkedin?: number;
    aptitude?: number;
    [key: string]: number | undefined;
  };
  today_tasks: DashboardTask[];
}

// =====================================================
// API call
// =====================================================

export async function getDashboardSummary(): Promise<DashboardData> {
  return apiRequest<DashboardData>("/api/v1/dashboard/summary", {
    method: "GET",
  });
}
