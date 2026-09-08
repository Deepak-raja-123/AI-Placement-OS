import { apiRequest } from "./api";

// POST /api/v1/communication/analyze-speech
// Backend expects: { audio_transcript: string }
export interface SpeechAnalysisRequest {
  audio_transcript: string;
}

export interface SpeechAnalysisResponse {
  words_per_minute: number;
  clarity_rating: string;
  grammar_errors: number;
  filler_words_detected: string[];
  confidence_index: number;
  ai_feedback: string;
}

export async function analyzeSpeech(
  transcript: string
): Promise<SpeechAnalysisResponse> {
  return apiRequest<SpeechAnalysisResponse>(
    "/api/v1/communication/analyze-speech",
    {
      method: "POST",
      body: JSON.stringify({ audio_transcript: transcript }),
    }
  );
}
