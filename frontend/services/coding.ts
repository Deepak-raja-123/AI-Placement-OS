import { apiRequest } from "./api";

// =====================================================
// Problem browsing types
// =====================================================

export interface CodingProblemListItem {
  id: string;
  title: string;
  description: string;
  difficulty: string;
  topic: string;
  company_tags: string[];
}

export interface SampleTestCase {
  input: string;
  expected_output: string;
}

export interface CodingProblemDetail {
  id: string;
  title: string;
  description: string;
  difficulty: string;
  topic: string;
  company_tags: string[];
  sample_test_cases: SampleTestCase[];
  hints?: string[];
  starter_code?: Record<string, string>;
  xp_reward?: number;
  estimated_minutes?: number;
}

// =====================================================
// Execution types
// =====================================================

export interface CodeExecuteRequest {
  language: string;
  code: string;
  problem_id: string;
}

export interface CodeExecuteResponse {
  status: string;
  stdout: string | null;
  stderr: string | null;
  runtime_ms: number;
  memory_mb: number;
  test_cases_passed: number;
  total_test_cases: number;
}

// =====================================================
// AI Review types
// =====================================================

export interface CodeReviewRequest {
  language: string;
  code: string;
}

export interface CodeReviewResponse {
  time_complexity: string;
  space_complexity: string;
  code_quality_score: number;
  ai_suggestions: string[];
}

export interface SaveCodingDraftRequest {
  problem_id: string;
  language: string;
  code: string;
}

export interface SaveCodingDraftResponse {
  saved: boolean;
  problem_id: string;
  language: string;
  updated_at: string;
}

export interface SavedCodeDraft {
  problem_id: string;
  language: string;
  code: string;
  updated_at: string;
}

export interface GetCodeDraftResponse {
  success: boolean;
  draft: SavedCodeDraft | null;
}

export interface CodingProgressResponse {
  total_problems: number;
  solved_problems: number;
  completed_problems: number;
  problems_attempted: number;
  problems_completed: number;
  successful_submissions: number;
  failed_submissions: number;
  completion_percentage: number;
  progress: Array<{
    problem_id: string;
    status: string;
    attempts: number;
    hints_used: number;
    xp_earned: number;
    last_language: string;
    solved_at: string | null;
    last_submission_at: string | null;
  }>;
}

// =====================================================
// GET /api/v1/coding/problems
// =====================================================

export async function getCodingProblems(): Promise<CodingProblemListItem[]> {
  return apiRequest<CodingProblemListItem[]>("/api/v1/coding/problems", {
    method: "GET",
  });
}

export async function getCodingProgress(): Promise<CodingProgressResponse> {
  return apiRequest<CodingProgressResponse>("/api/v1/coding/progress", {
    method: "GET",
  });
}

// =====================================================
// GET /api/v1/coding/problems/{problem_id}
// =====================================================

export async function getCodingProblem(
  problemId: string
): Promise<CodingProblemDetail> {
  return apiRequest<CodingProblemDetail>(
    `/api/v1/coding/problems/${problemId}`,
    { method: "GET" }
  );
}

// =====================================================
// POST /api/v1/coding/execute
// =====================================================

export async function executeCode(
  data: CodeExecuteRequest
): Promise<CodeExecuteResponse> {
  return apiRequest<CodeExecuteResponse>("/api/v1/coding/execute", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

// =====================================================
// POST /api/v1/coding/ai-review
// =====================================================

export async function reviewCode(
  data: CodeReviewRequest
): Promise<CodeReviewResponse> {
  return apiRequest<CodeReviewResponse>("/api/v1/coding/ai-review", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

// =====================================================
// POST /api/v1/coding/save
// =====================================================

export async function saveCodingDraft(
  data: SaveCodingDraftRequest
): Promise<SaveCodingDraftResponse> {
  return apiRequest<SaveCodingDraftResponse>("/api/v1/coding/save", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

// =====================================================
// GET /api/v1/coding/draft
// =====================================================

export async function getSavedCode(
  problemId: string,
  language: string
): Promise<GetCodeDraftResponse> {
  const query = new URLSearchParams({
    problem_id: problemId,
    language,
  });

  return apiRequest<GetCodeDraftResponse>(`/api/v1/coding/draft?${query.toString()}`, {
    method: "GET",
  });
}
