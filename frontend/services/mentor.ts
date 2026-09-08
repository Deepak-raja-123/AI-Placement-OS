import { apiRequest } from "./api";

export interface MentorChatRequest {
  message: string;
  conversation_history?: { role: string; content: string }[];
}

export interface MentorChatResponse {
  sender: string;
  reply: string;
  suggested_actions: string[];
}

export async function sendMentorMessage(
  message: string,
  history: { role: string; content: string }[] = []
): Promise<MentorChatResponse> {
  return apiRequest<MentorChatResponse>("/api/v1/mentor/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      conversation_history: history,
    }),
  });
}
