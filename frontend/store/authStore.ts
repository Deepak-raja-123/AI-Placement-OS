// store/authStore.ts
import { create } from "zustand";
import { UserProfile, ReadinessBreakdown, Task } from "@/types";

interface AppState {
  // User info — populated from dashboard API response
  user: UserProfile | null;
  readiness: ReadinessBreakdown;
  streakDays: number;
  xp: number;
  coins: number;
  tasks: Task[];

  // Actions
  setUser: (user: UserProfile) => void;
  updateUser: (patch: Partial<UserProfile>) => void;
  clearAuth: () => void;
  toggleTask: (taskId: string) => void;
  setXp: (xp: number) => void;

  /** Bulk update called after dashboard API responds */
  setDashboard: (data: {
    user: Partial<UserProfile>;
    readiness: Partial<ReadinessBreakdown>;
    streakDays: number;
    xp: number;
    coins: number;
  }) => void;
}

const defaultReadiness: ReadinessBreakdown = {
  overall: 0,
  coding: 0,
  communication: 0,
  resume: 0,
  technical: 0,
  projects: 0,
  github: 0,
  linkedin: 0,
  aptitude: 0,
};

export const useStore = create<AppState>((set) => ({
  // Initial state — empty until the API responds
  user: null,
  readiness: defaultReadiness,
  streakDays: 0,
  xp: 0,
  coins: 0,
  tasks: [],

  setUser: (user) => set({ user }),

  updateUser: (patch) =>
    set((state) => ({
      user: state.user ? { ...state.user, ...patch } : state.user,
    })),

  clearAuth: () => set({ user: null, readiness: defaultReadiness, streakDays: 0, xp: 0, coins: 0, tasks: [] }),

  toggleTask: (taskId) =>
    set((state) => ({
      tasks: state.tasks.map((task) =>
        task.id === taskId ? { ...task, completed: !task.completed } : task
      ),
    })),

  setXp: (xp) => set({ xp }),

  setDashboard: ({ user, readiness, streakDays, xp, coins }) =>
    set((state) => ({
      user: state.user
        ? { ...state.user, ...user }
        : ({ ...user } as UserProfile),
      readiness: { ...defaultReadiness, ...readiness },
      streakDays,
      xp,
      coins,
    })),
}));
