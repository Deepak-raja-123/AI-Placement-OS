import { apiRequest } from "./api";

export interface ReadinessTrendPoint {
  date: string;
  score: number;
}

export interface AnalyticsResponse {
  weekly_study_hours: { day: string; hours: number }[];
  coding_problems: { easy: number; medium: number; hard: number; total: number };
  readiness_history: ReadinessTrendPoint[];
  summary: {
    total_study_hours: number;
    total_problems_solved: number;
    current_readiness_score: number;
  };
}

const emptyAnalytics: AnalyticsResponse = {
  weekly_study_hours: [],
  coding_problems: { easy: 0, medium: 0, hard: 0, total: 0 },
  readiness_history: [],
  summary: {
    total_study_hours: 0,
    total_problems_solved: 0,
    current_readiness_score: 0,
  },
};

function normalizeAnalyticsResponse(payload: Partial<AnalyticsResponse> | null | undefined): AnalyticsResponse {
  return {
    weekly_study_hours: Array.isArray(payload?.weekly_study_hours)
      ? payload.weekly_study_hours
      : emptyAnalytics.weekly_study_hours,
    coding_problems: {
      ...emptyAnalytics.coding_problems,
      ...(payload?.coding_problems ?? {}),
    },
    readiness_history: Array.isArray(payload?.readiness_history)
      ? payload.readiness_history
      : emptyAnalytics.readiness_history,
    summary: {
      ...emptyAnalytics.summary,
      ...(payload?.summary ?? {}),
    },
  };
}

export async function getUserAnalytics(): Promise<AnalyticsResponse> {
  const response = await apiRequest<Partial<AnalyticsResponse> | null>("/api/v1/analytics/user-performance", {
    method: "GET",
  });
  return normalizeAnalyticsResponse(response);
}

export interface JobMarketBucket {
  label: string;
  count: number;
}

export interface JobMarketAnalytics {
  total_jobs: number;
  jobs_by_city: JobMarketBucket[];
  jobs_by_state: JobMarketBucket[];
  jobs_by_role: JobMarketBucket[];
  jobs_by_skill: JobMarketBucket[];
  jobs_by_experience: JobMarketBucket[];
  jobs_by_employment_type: JobMarketBucket[];
  remote_jobs: number;
  onsite_or_unspecified_jobs: number;
  remote_available: boolean;
  salary: { available: boolean; min: number | null; max: number | null; average: number | null; currency: string | null };
}

export async function getJobMarketAnalytics(): Promise<JobMarketAnalytics> {
  return apiRequest<JobMarketAnalytics>("/api/v1/jobs/analytics", { method: "GET" });
}
