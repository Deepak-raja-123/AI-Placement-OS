import { apiRequest } from "./api";

export interface RoadmapMilestone {
  id: string;
  title: string;
  status: string;
  topics: string[];
}

export interface RoadmapResponse {
  year: string;
  target_company: string;
  milestones: RoadmapMilestone[];
}

export interface ToggleTopicRequest {
  topic_id: string;
  completed: boolean;
}

export async function getRoadmap(): Promise<RoadmapResponse> {
  return apiRequest<RoadmapResponse>("/api/v1/roadmap/", {
    method: "GET",
  });
}

export async function toggleTopic(
  data: ToggleTopicRequest
): Promise<{ message: string; topic_id: string; completed: boolean }> {
  return apiRequest("/api/v1/roadmap/topic/toggle", {
    method: "POST",
    body: JSON.stringify(data),
  });
}
