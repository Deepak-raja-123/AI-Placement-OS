import { apiRequest } from "./api";

// POST /api/v1/interview/start
export interface StartInterviewRequest {
  interview_type: string;
  target_company: string;
}

export interface InterviewQuestion {
  id: string;
  question: string;
}

export interface StartInterviewResponse {
  session_id: string;
  interview_type: string;
  target_company: string;
  first_question: InterviewQuestion;
}

// POST /api/v1/interview/submit-answer
export interface SubmitAnswerRequest {
  session_id: string;
  question_id: string;
  user_transcript_or_text: string;
}

export interface EvaluationResult {
  grammar_score: number;
  confidence_score: number;
  technical_accuracy: number;
  overall_question_score: number;
  ai_feedback: string;
  next_question: InterviewQuestion | null;
}

export interface SubmitAnswerResponse {
  session_id: string;
  evaluation: EvaluationResult;
}

export async function startInterview(
  data: StartInterviewRequest
): Promise<StartInterviewResponse> {
  return apiRequest<StartInterviewResponse>("/api/v1/interview/start", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function submitAnswer(
  data: SubmitAnswerRequest
): Promise<SubmitAnswerResponse> {
  return apiRequest<SubmitAnswerResponse>("/api/v1/interview/submit-answer", {
    method: "POST",
    body: JSON.stringify(data),
  });
}
