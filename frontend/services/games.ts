import { apiRequest } from "./api";

export interface GameDefinition {
  id: string;
  title: string;
  description: string;
  skill: string;
  max_score: number;
  xp_cap: number;
}

export interface GameHistoryItem {
  id: string;
  game_type: string;
  score: number;
  max_score: number;
  xp_earned: number;
  duration_ms: number;
  played_at: string;
}

export interface GamesResponse {
  games: GameDefinition[];
  stats: { total_played: number; best_score: number; xp: number };
  history: GameHistoryItem[];
}

export interface GameResultResponse {
  id: string;
  game_type: string;
  score: number;
  max_score: number;
  xp_earned: number;
  total_xp: number;
  played_at: string;
  duplicate?: boolean;
}

export function getGames(): Promise<GamesResponse> {
  return apiRequest<GamesResponse>("/api/v1/games");
}

export function submitGameResult(payload: {
  game_type: string;
  score: number;
  max_score: number;
  duration_ms: number;
  attempt_id: string;
}): Promise<GameResultResponse> {
  return apiRequest<GameResultResponse>("/api/v1/games/results", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getGameHistory(): Promise<GameHistoryItem[]> {
  return apiRequest<GameHistoryItem[]>("/api/v1/games/history");
}

export function getLeaderboard(period?: string): Promise<{ rank: number; user: string; score: number; xp: number; rounds?: number }[]> {
  const qs = period && period !== 'global' ? `?period=${period}` : '';
  return apiRequest(`/api/v1/games/leaderboard${qs}`);
}

export interface GameAchievement {
  id: string;
  title: string;
  description?: string;
  unlocked: boolean;
  unlocked_at?: string | null;
}

export function getGameAchievements(): Promise<GameAchievement[]> {
  return apiRequest<GameAchievement[]>("/api/v1/games/achievements");
}

// ─── Connections ────────────────────────────────────────────────────────────

export interface ConnectionProfile {
  id: string;
  name: string;
  role: string;
  skills: string[];
  industry: string;
  location: string;
  career_goal: string;
}

export interface ConnectionsTodayResponse {
  challenge_id: string;
  challenge_date: string;
  prompt: string;
  profiles: ConnectionProfile[];
  already_completed: boolean;
  result: ConnectionsResult | null;
}

export interface ConnectionsResult {
  score: number;
  mistakes: number;
  duration_seconds: number;
  xp_earned: number;
  is_perfect: boolean;
  won: boolean;
  completed_at: string;
}

export interface ConnectionsCompletePayload {
  challenge_id: string;
  selected_profile_ids: string[];
  duration_seconds: number;
  attempt_id: string;
}

export interface ConnectionsCompleteResponse {
  duplicate: boolean;
  score: number;
  accuracy: number;
  correct_answers: number;
  wrong_answers: number;
  xp_earned: number;
  total_xp: number;
  is_perfect: boolean;
  won: boolean;
}

export interface ConnectionsHistoryItem {
  id: string;
  challenge_id: string;
  challenge_date: string;
  score: number;
  mistakes: number;
  duration_seconds: number;
  xp_earned: number;
  is_perfect: boolean;
  won: boolean;
  completed_at: string;
}

export interface ConnectionsLeaderboardRow {
  rank: number;
  user_name: string;
  score: number;
  mistakes: number;
  duration_seconds: number;
  xp_earned: number;
  is_perfect: boolean;
  won: boolean;
}

export function getConnectionsToday(): Promise<ConnectionsTodayResponse> {
  return apiRequest<ConnectionsTodayResponse>("/api/v1/games/connections/today");
}

export function completeConnections(
  payload: ConnectionsCompletePayload,
): Promise<ConnectionsCompleteResponse> {
  return apiRequest<ConnectionsCompleteResponse>("/api/v1/games/connections/complete", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getConnectionsHistory(): Promise<ConnectionsHistoryItem[]> {
  return apiRequest<ConnectionsHistoryItem[]>("/api/v1/games/connections/history");
}

export function getConnectionsLeaderboard(): Promise<ConnectionsLeaderboardRow[]> {
  return apiRequest<ConnectionsLeaderboardRow[]>("/api/v1/games/connections/leaderboard");
}