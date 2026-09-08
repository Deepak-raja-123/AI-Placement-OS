import { apiRequest } from "./api";

export interface CommunityPost {
  id: string;
  author: string;
  title: string;
  upvotes: number;
  comments_count: number;
}

export interface CommunityFeedResponse {
  posts: CommunityPost[];
}

export interface CreatePostRequest {
  title: string;
  content: string;
  tags: string[];
}

export interface CreatePostResponse {
  message: string;
  post_id: string;
}

export async function getCommunityFeed(): Promise<CommunityFeedResponse> {
  return apiRequest<CommunityFeedResponse>("/api/v1/community/feed", {
    method: "GET",
  });
}

export async function createPost(
  data: CreatePostRequest
): Promise<CreatePostResponse> {
  return apiRequest<CreatePostResponse>("/api/v1/community/post", {
    method: "POST",
    body: JSON.stringify(data),
  });
}
