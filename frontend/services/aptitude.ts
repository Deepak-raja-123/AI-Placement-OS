import { apiRequest } from "./api";

export interface AptitudeQuestion {
  id: string;
  category: string;
  topic?: string;
  difficulty?: string;
  question: string;
  options: string[];
}

export interface AptitudeQuizResponse {
  quiz_id: string;
  questions: AptitudeQuestion[];
}

export async function getDailyQuiz(): Promise<AptitudeQuizResponse> {
  return apiRequest<AptitudeQuizResponse>("/api/v1/aptitude/daily-quiz", {
    method: "GET",
  });
}

export interface AptitudeAnswerResponse {
  correct: boolean;
  correct_answer: string;
  correct_option: string;
  explanation?: string | null;
  next_question: AptitudeQuestion | null;
}

export interface AptitudeProgressResponse {
  questions_attempted: number;
  correct_answers: number;
  incorrect_answers: number;
  accuracy: number;
  total_score: number;
}

export async function submitAptitudeAnswer(payload: {
  quiz_id: string;
  question_id: string;
  answer: string;
}): Promise<AptitudeAnswerResponse> {
  return apiRequest<AptitudeAnswerResponse>("/api/v1/aptitude/answer", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getAptitudeProgress(): Promise<AptitudeProgressResponse> {
  return apiRequest<AptitudeProgressResponse>("/api/v1/aptitude/progress", {
    method: "GET",
  });
}

// ─── NEW: Persistent answer storage ──────────────────────────────────────────

export interface SaveAptitudeAnswerRequest {
  quiz_id: string;
  question_id: string;
  question: string;
  category: string;
  topic?: string | null;
  difficulty?: string | null;
  selected_answer: string;
  correct_answer: string;
  is_correct: boolean;
  time_taken_seconds?: number | null;
}

export interface SaveAptitudeAnswerResponse {
  id: string;
  quiz_id: string;
  question_id: string;
  is_correct: boolean;
  saved: boolean;
}

export async function saveAptitudeAnswer(
  payload: SaveAptitudeAnswerRequest,
): Promise<SaveAptitudeAnswerResponse> {
  return apiRequest<SaveAptitudeAnswerResponse>("/api/v1/aptitude/answers", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export interface AptitudeHistoryItem {
  id: string;
  question_id: string;
  question?: string | null;
  category?: string | null;
  topic?: string | null;
  difficulty?: string | null;
  selected_answer: string;
  correct_answer: string;
  is_correct: boolean;
  time_taken_seconds?: number | null;
  answered_at?: string | null;
  created_at?: string | null;
}

export interface AptitudeHistoryResponse {
  items: AptitudeHistoryItem[];
  total: number;
  page: number;
  page_size: number;
}

export async function getAptitudeHistory(
  page: number = 1,
  pageSize: number = 20,
  category?: string,
  correctOnly?: boolean,
): Promise<AptitudeHistoryResponse> {
  const params = new URLSearchParams();
  params.append("page", String(page));
  params.append("page_size", String(pageSize));
  if (category) params.append("category", category);
  if (correctOnly !== undefined) params.append("correct_only", String(correctOnly));

  return apiRequest<AptitudeHistoryResponse>(
    `/api/v1/aptitude/history?${params.toString()}`,
    {
      method: "GET",
    },
  );
}

export interface AptitudeCategoryStats {
  attempted: number;
  correct: number;
  accuracy: number;
}

export interface AptitudeStatsResponse {
  total_attempted: number;
  correct: number;
  incorrect: number;
  accuracy: number;
  current_streak: number;
  best_streak: number;
  by_category: Record<string, AptitudeCategoryStats>;
}

export async function getAptitudeStats(): Promise<AptitudeStatsResponse> {
  return apiRequest<AptitudeStatsResponse>("/api/v1/aptitude/stats", {
    method: "GET",
  });
}

// ─── AI Hint ─────────────────────────────────────────────────────────────────

export interface AptitudeHintRequest {
  question: string;
  options: string[];
  category: string;
  difficulty?: string | null;
  selected_answer?: string | null;
}

export interface AptitudeHintResponse {
  hint: string;
  concept: string;
  next_step: string;
  difficulty: string;
}

export async function getAptitudeHint(
  payload: AptitudeHintRequest,
): Promise<AptitudeHintResponse> {
  return apiRequest<AptitudeHintResponse>("/api/v1/aptitude/hint", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

