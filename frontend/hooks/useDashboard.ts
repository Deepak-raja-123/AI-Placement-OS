// hooks/useDashboard.ts
"use client";

import { useState, useEffect, useCallback } from "react";
import { useRouter } from "next/navigation";
import { getDashboardSummary, DashboardData, DashboardTask } from "@/services/dashboard";
import { isAuthenticated } from "@/services/auth";

interface UseDashboardReturn {
  data: DashboardData | null;
  tasks: DashboardTask[];
  loading: boolean;
  error: string | null;
  toggleTask: (taskId: string) => void;
}

export function useDashboard(): UseDashboardReturn {
  const router = useRouter();

  const [data, setData] = useState<DashboardData | null>(null);
  // tasks are stored separately so toggleTask can mutate locally
  const [tasks, setTasks] = useState<DashboardTask[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Redirect unauthenticated users to login
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    let cancelled = false;

    async function fetchDashboard() {
      try {
        setLoading(true);
        setError(null);

        const result = await getDashboardSummary();

        if (!cancelled) {
          setData(result);
          setTasks(result.today_tasks ?? []);
        }
      } catch (err) {
        if (!cancelled) {
          const message =
            err instanceof Error ? err.message : "Failed to load dashboard.";

          // If 401 — token expired, send back to login
          if (message.includes("401")) {
            router.push("/login");
            return;
          }

          setError(message);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    fetchDashboard();

    return () => {
      cancelled = true;
    };
  }, [router]);

  // Local toggle — marks a task complete/incomplete in the UI
  // without a backend round-trip (no task-completion endpoint yet)
  const toggleTask = useCallback((taskId: string) => {
    setTasks((prev) =>
      prev.map((t) => (t.id === taskId ? { ...t, completed: !t.completed } : t))
    );
  }, []);

  return { data, tasks, loading, error, toggleTask };
}
