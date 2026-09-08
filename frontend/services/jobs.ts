import { apiRequest } from "./api";

/**
 * Represents a single job listing from the Adzuna API.
 */
export interface Job {
  id: string;
  title: string;
  company: string;
  location: string;
  description?: string;
  salary_min?: number;
  salary_max?: number;
  currency?: string;
  contract_type?: string;
  contract_time?: string;
  category?: string;
  created?: string;
  redirect_url?: string;
  match_score?: number;
  matched_skills?: string[];
  missing_skills?: string[];
  recommendation?: string;
  why_matches?: string[];
  match_factors?: {
    skills?: number;
    role?: number;
    experience?: number | null;
    location?: number;
    education?: number;
  };
}

/**
 * Job search request parameters.
 */
export interface JobSearchParams {
  keyword?: string;
  location?: string;
  page?: number;
  results_per_page?: number;
  category?: string;
  full_time?: boolean;
  permanent?: boolean;
  salary_min?: number;
  sort_by?: string;
  country_code?: string;
}

/**
 * Paginated job search response.
 */
export interface JobsSearchResponse {
  jobs: Job[];
  total: number;
  page: number;
  pages: number;
  results_per_page: number;
}

/**
 * Legacy response format (kept for backward compatibility).
 */
export interface JobsResponse {
  jobs: Job[];
}

/**
 * Search for jobs using the backend Adzuna integration.
 *
 * @param params - Search parameters
 * @returns Promise containing job listings and pagination info
 */
export async function searchJobs(
  params?: JobSearchParams
): Promise<JobsSearchResponse> {
  const searchParams = new URLSearchParams();

  if (params) {
    if (params.keyword) searchParams.append("keyword", params.keyword);
    if (params.location) searchParams.append("location", params.location);
    if (params.page) searchParams.append("page", params.page.toString());
    if (params.results_per_page)
      searchParams.append("results_per_page", params.results_per_page.toString());
    if (params.category) searchParams.append("category", params.category);
    if (params.full_time !== undefined)
      searchParams.append("full_time", params.full_time.toString());
    if (params.permanent !== undefined)
      searchParams.append("permanent", params.permanent.toString());
    if (params.salary_min)
      searchParams.append("salary_min", params.salary_min.toString());
    if (params.sort_by) searchParams.append("sort_by", params.sort_by);
    if (params.country_code) searchParams.append("country_code", params.country_code);
  }

  const queryString = searchParams.toString();
  const endpoint = queryString
    ? `/api/v1/jobs/search?${queryString}`
    : "/api/v1/jobs/search";

  return apiRequest<JobsSearchResponse>(endpoint, {
    method: "GET",
    redirectOnUnauthorized: false,
  });
}

/**
 * Get job listings (legacy endpoint for backward compatibility).
 *
 * @deprecated Use searchJobs() instead
 * @returns Promise containing job listings
 */
export async function getJobs(): Promise<JobsResponse> {
  return apiRequest<JobsResponse>("/api/v1/jobs/", {
    method: "GET",
  });
}

export async function getSavedJobs(): Promise<Job[]> {
  return apiRequest<Job[]>("/api/v1/jobs/saved", { method: "GET" });
}

export async function saveJob(job: Job): Promise<Job> {
  return apiRequest<Job>("/api/v1/jobs/saved", {
    method: "POST",
    body: JSON.stringify({ job }),
  });
}

export async function unsaveJob(jobId: string): Promise<void> {
  await apiRequest<void>(`/api/v1/jobs/saved/${encodeURIComponent(jobId)}`, {
    method: "DELETE",
  });
}

export async function getSavedJob(jobId: string): Promise<Job> {
  return apiRequest<Job>(`/api/v1/jobs/saved/${encodeURIComponent(jobId)}`, {
    method: "GET",
  });
}

export async function getRecommendations(jobs: Job[], limit = 10): Promise<Job[]> {
  return apiRequest<Job[]>("/api/v1/jobs/recommendations", {
    method: "POST",
    body: JSON.stringify({ jobs, limit }),
  });
}

export async function matchJob(job: Job): Promise<Job> {
  return apiRequest<Job>("/api/v1/jobs/match", {
    method: "POST",
    body: JSON.stringify({ job }),
  });
}

