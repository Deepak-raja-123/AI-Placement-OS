'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { BarChart3, Loader2, AlertCircle, TrendingUp } from 'lucide-react';
import { getUserAnalytics, AnalyticsResponse } from '@/services/analytics';
import { isAuthenticated } from '@/services/auth';

export default function AnalyticsPage() {
  const router = useRouter();
  const [data, setData] = useState<AnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    getUserAnalytics()
      .then(setData)
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed to load analytics.';
        if (msg.includes('401')) { router.push('/login'); return; }
        setError(msg);
      })
      .finally(() => setLoading(false));
  }, [router]);

  if (loading) return (
    <div className="flex min-h-screen bg-slate-950"><Sidebar /><div className="flex-1 flex flex-col min-w-0"><Navbar />
      <main className="flex-1 flex items-center justify-center">
        <div className="flex flex-col items-center gap-3 text-slate-400">
          <Loader2 className="w-8 h-8 animate-spin text-indigo-500" />
          <p className="text-sm">Loading your analytics...</p>
        </div>
      </main>
    </div></div>
  );

  if (error || !data) return (
    <div className="flex min-h-screen bg-slate-950"><Sidebar /><div className="flex-1 flex flex-col min-w-0"><Navbar />
      <main className="flex-1 flex items-center justify-center">
        <div className="flex flex-col items-center gap-3 text-center max-w-sm">
          <AlertCircle className="w-8 h-8 text-red-500" />
          <p className="text-sm text-red-400">Unable to load analytics. Please try again.</p>
        </div>
      </main>
    </div></div>
  );

  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const maxHours = Math.max(...data.weekly_study_hours.map(({ hours }) => hours), 1);

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="p-6 space-y-6">
          <div>
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <BarChart3 className="w-6 h-6 text-blue-400" />
              Performance Analytics
            </h2>
            <p className="text-sm text-slate-400 mt-1">
              Your real placement activity and progress.
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Weekly Hours */}
            <div className="glass-card p-6 rounded-2xl border border-slate-800">
              <h3 className="text-sm font-bold text-slate-200 mb-5 uppercase tracking-wider">Weekly Study Hours</h3>
              <div className="flex items-end justify-between gap-2 h-36">
                {data.weekly_study_hours.map(({ day, hours }, i) => (
                  <div key={i} className="flex flex-col items-center gap-1.5 flex-1">
                    <span className="text-xs text-slate-400">{hours}h</span>
                    <div
                      className="w-full bg-indigo-500 rounded-t-lg transition-all"
                      style={{ height: `${(hours / maxHours) * 100}%`, minHeight: '4px' }}
                    />
                    <span className="text-[10px] text-slate-500">{day ?? days[i] ?? i}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Coding Problems */}
            <div className="glass-card p-6 rounded-2xl border border-slate-800">
              <h3 className="text-sm font-bold text-slate-200 mb-5 uppercase tracking-wider">Coding Problems Solved</h3>
              <div className="space-y-3">
                {Object.entries(data.coding_problems).filter(([level]) => level !== 'total').map(([level, count]) => (
                  <div key={level}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-400 capitalize">{level}</span>
                      <span className="font-bold text-slate-200">{count}</span>
                    </div>
                    <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full ${level === 'easy' ? 'bg-emerald-500' : level === 'medium' ? 'bg-amber-500' : 'bg-red-500'}`}
                        style={{ width: `${Math.min((count / 100) * 100, 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Readiness Trend */}
            <div className="glass-card p-6 rounded-2xl border border-slate-800 lg:col-span-2">
              <h3 className="text-sm font-bold text-slate-200 mb-5 uppercase tracking-wider flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-indigo-400" />
                Readiness Score History
              </h3>
              <div className="flex items-end gap-4 overflow-x-auto pb-2">
                {data.readiness_history.length === 0 ? (
                  <p className="text-sm text-slate-500">No activity recorded yet.</p>
                ) : data.readiness_history.map((point) => (
                  <div key={point.date} className="flex flex-col items-center gap-2 shrink-0">
                    <span className="text-xs font-bold text-indigo-300">{point.score}%</span>
                    <div
                      className="w-12 bg-indigo-500 rounded-t-lg"
                      style={{ height: `${point.score}px`, maxHeight: '100px' }}
                    />
                    <span className="text-[10px] text-slate-500 whitespace-nowrap">{point.date}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
