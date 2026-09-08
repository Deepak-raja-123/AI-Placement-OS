import { apiRequest } from "./api";

export interface ProfileData {
  college: string;
  degree: string;
  department: string;
  current_year: string;
  cgpa: number;
  backlogs: number;

  programming_languages: string[];
  technologies: string[];
  known_skills: string[];

  dream_company: string;
  dream_package: string;

  available_daily_hours: number;

  coding_level: string;
  english_level: string;
  aptitude_level: string;

  github_url?: string | null;
  linkedin_url?: string | null;
  portfolio_url?: string | null;
}

export interface ProfileResponse extends ProfileData {
  id: string;
  user_id: string;
  overall_readiness_score: number;
  readiness_breakdown: Record<string, number>;
}


// ============================================================
// CREATE PROFILE
// POST /api/v1/profile
// ============================================================

export async function createProfile(
  profile: ProfileData
): Promise<ProfileResponse> {
  return await apiRequest<ProfileResponse>(
    "/api/v1/profile",
    {
      method: "POST",
      body: JSON.stringify(profile),
    }
  );
}


// ============================================================
// GET PROFILE
// GET /api/v1/profile
// ============================================================

export async function getProfile(): Promise<ProfileResponse> {
  return await apiRequest<ProfileResponse>(
    "/api/v1/profile",
    {
      method: "GET",
    }
  );
}


// ============================================================
// UPDATE PROFILE
// PUT /api/v1/profile
// ============================================================

export async function updateProfile(
  profile: ProfileData
): Promise<ProfileResponse> {
  return await apiRequest<ProfileResponse>(
    "/api/v1/profile",
    {
      method: "PUT",
      body: JSON.stringify(profile),
    }
  );
}


// ============================================================
// DELETE PROFILE
// DELETE /api/v1/profile
// ============================================================

export async function deleteProfile(): Promise<{
  message: string;
}> {
  return await apiRequest<{ message: string }>(
    "/api/v1/profile",
    {
      method: "DELETE",
    }
  );
}