'use client';

import React, { useEffect } from 'react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { CursorSpotlight } from '@/components/common/CursorSpotlight';
import { TiltCard } from '@/components/common/TiltCard';
import { useDashboard } from '@/hooks/useDashboard';
import { useStore } from '@/store/authStore';
import { Target, CheckCircle, Clock, Loader2, AlertCircle } from 'lucide-react';

export default function DashboardPage() {
  const {
    data,
    tasks,
    loading,
    error,
    aptitudeProgress,
    codingProgress,
    progressLoading,
    progressError,
    toggleTask,
  } = useDashboard();
  const { setDashboard } = useStore();

  // Sync API data into the Zustand store so Navbar (streakDays, xp, coins, user)
  // renders real values without needing to prop-drill.
  useEffect(() => {
    if (!data) return;

    setDashboard({
      user: {
        fullName: data.user_name,
        dreamCompany: data.dream_company,
        dreamPackage: data.dream_package,
      },
      readiness: {
        overall: data.overall_readiness,
        coding: data.breakdown.coding ?? 0,
        communication: data.breakdown.communication ?? 0,
        resume: data.breakdown.resume ?? 0,
        technical: data.breakdown.technical ?? 0,
        projects: data.breakdown.projects ?? 0,
        github: data.breakdown.github ?? 0,
        linkedin: data.breakdown.linkedin ?? 0,
        aptitude: data.breakdown.aptitude ?? 0,
      },
      streakDays: data.streak_days,
      xp: data.xp,
      coins: data.coins,
    });
  }, [data, setDashboard]);

  // ─── Loading state ───────────────────────────────────────
  if (loading) {
    return (
      <div className="flex min-h-screen bg-slate-950">
        <Sidebar />
        <div className="flex-1 flex flex-col min-w-0">
          <Navbar />
          <main className="flex-1 flex items-center justify-center">
            <div className="flex flex-col items-center gap-3 text-slate-400">
              <Loader2 className="w-8 h-8 animate-spin text-indigo-500" />
              <p className="text-sm">Loading your dashboard...</p>
            </div>
          </main>
        </div>
      </div>
    );
  }

  // ─── Error state ─────────────────────────────────────────
  if (error || !data) {
    return (
      <div className="flex min-h-screen bg-slate-950">
        <Sidebar />
        <div className="flex-1 flex flex-col min-w-0">
          <Navbar />
          <main className="flex-1 flex items-center justify-center">
            <div className="flex flex-col items-center gap-3 text-slate-400 max-w-sm text-center">
              <AlertCircle className="w-8 h-8 text-red-500" />
              <p className="text-sm text-red-400">
                {error ?? 'Could not load dashboard data.'}
              </p>
              <p className="text-xs text-slate-500">
                Make sure your profile is set up and try refreshing.
              </p>
            </div>
          </main>
        </div>
      </div>
    );
  }

  // ─── Derived values ──────────────────────────────────────
  const overall = data.overall_readiness;
  const breakdown = data.breakdown;

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />

        <main className="p-6 space-y-6 overflow-y-auto">

          {/* Welcome Banner */}
          <div className="glass-panel p-6 rounded-2xl border border-indigo-500/20 relative overflow-hidden flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
            <div className="z-10">
              <h2 className="text-2xl font-bold text-white">
                Welcome back, {data.user_name}! 👋
              </h2>
              <p className="text-sm text-slate-400 mt-1">
                Your target is{' '}
                <span className="text-indigo-400 font-semibold">
                  {data.dream_company || 'your dream company'}
                </span>
                {data.dream_package ? ` (${data.dream_package})` : ''}.
                {' '}Keep grinding to reach 85%+ readiness.
              </p>
            </div>
            <TiltCard className="block z-10">
              <CursorSpotlight className="glass-card px-4 py-3 rounded-xl border border-indigo-500/30 flex items-center gap-3">
                <Target className="w-8 h-8 text-indigo-400" />
                <div>
                  <p className="text-[10px] uppercase tracking-wider text-slate-400 font-bold">
                    Dream Goal
                  </p>
                  <p className="text-sm font-bold text-slate-100">
                    {data.dream_company || '—'}{data.dream_package ? ` • ${data.dream_package}` : ''}
                  </p>
                </div>
              </CursorSpotlight>
            </TiltCard>
          </div>

          {/* Readiness Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

            {/* Overall Score Card */}
            <TiltCard className="block">
              <CursorSpotlight className="glass-card p-6 rounded-2xl border border-slate-800 flex flex-col items-center justify-center text-center relative h-full">
                <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider mb-2">
                  Overall Placement Readiness
                </span>
                <div className="relative w-36 h-36 flex items-center justify-center my-2">
                  <svg className="w-full h-full transform -rotate-90">
                    <circle
                      cx="72" cy="72" r="60"
                      stroke="currentColor" strokeWidth="12"
                      className="text-slate-800" fill="transparent"
                    />
                    <circle
                      cx="72" cy="72" r="60"
                      stroke="currentColor" strokeWidth="12"
                      className="text-indigo-500" fill="transparent"
                      strokeDasharray={377}
                      strokeDashoffset={377 - (377 * overall) / 100}
                      strokeLinecap="round"
                    />
                  </svg>
                  <span className="absolute text-4xl font-extrabold text-white">
                    {overall}%
                  </span>
                </div>
                <p className="text-xs text-slate-400 mt-2">
                  AI Coach Assessment:{' '}
                  <span className="text-emerald-400 font-semibold">
                    {overall >= 75 ? 'On Track for Placement' : overall >= 50 ? 'Good Progress' : 'Needs Improvement'}
                  </span>
                </p>
              </CursorSpotlight>
            </TiltCard>

            {/* Skill Breakdown */}
            <TiltCard className="block lg:col-span-2">
              <CursorSpotlight className="glass-card p-6 rounded-2xl border border-slate-800 space-y-3 h-full">
                <h3 className="text-sm font-bold text-slate-200 mb-4 uppercase tracking-wider">
                  Skill Assessment Breakdown
                </h3>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  {[
                    { label: 'Coding DSA',    score: breakdown.coding ?? 0,         color: 'bg-indigo-500' },
                    { label: 'Communication', score: breakdown.communication ?? 0,  color: 'bg-cyan-500' },
                    { label: 'Resume ATS',    score: breakdown.resume ?? 0,         color: 'bg-emerald-500' },
                    { label: 'Technical',     score: breakdown.technical ?? 0,      color: 'bg-purple-500' },
                    { label: 'Projects',      score: breakdown.projects ?? 0,       color: 'bg-amber-500' },
                    { label: 'GitHub Profile',score: breakdown.github ?? 0,         color: 'bg-pink-500' },
                    { label: 'LinkedIn',      score: breakdown.linkedin ?? 0,       color: 'bg-blue-500' },
                    { label: 'Aptitude',      score: breakdown.aptitude ?? 0,       color: 'bg-rose-500' },
                  ].map((item) => (
                    <div
                      key={item.label}
                      className="bg-slate-900/60 p-3 rounded-xl border border-slate-800/80"
                    >
                      <div className="flex justify-between items-center text-xs mb-1.5">
                        <span className="text-slate-400">{item.label}</span>
                        <span className="font-bold text-slate-200">{item.score}%</span>
                      </div>
                      <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                        <div
                          className={`h-full ${item.color}`}
                          style={{ width: `${item.score}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </CursorSpotlight>
            </TiltCard>
          </div>

          {/* Practice Progress */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <TiltCard className="block">
              <CursorSpotlight className="glass-card p-6 rounded-2xl border border-slate-800 h-full">
                <h3 className="text-base font-bold text-white mb-4">Aptitude Progress</h3>

                {progressLoading ? (
                  <p className="text-sm text-slate-400">Loading your progress...</p>
                ) : progressError ? (
                  <p className="text-sm text-red-400">Unable to load progress.</p>
                ) : !aptitudeProgress || aptitudeProgress.questions_attempted === 0 ? (
                  <div className="space-y-2">
                    <p className="text-sm text-slate-400">No aptitude attempts yet</p>
                    <p className="text-xs text-slate-500">No progress yet. Start practicing to see your progress.</p>
                  </div>
                ) : (
                  <div className="grid grid-cols-2 gap-3">
                    <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Questions Attempted</p>
                      <p className="mt-2 text-2xl font-bold text-white">{aptitudeProgress.questions_attempted}</p>
                    </div>
                    <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Correct</p>
                      <p className="mt-2 text-2xl font-bold text-emerald-400">{aptitudeProgress.correct_answers}</p>
                    </div>
                    <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Incorrect</p>
                      <p className="mt-2 text-2xl font-bold text-rose-400">{aptitudeProgress.incorrect_answers}</p>
                    </div>
                    <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Accuracy</p>
                      <p className="mt-2 text-2xl font-bold text-indigo-400">{aptitudeProgress.accuracy}%</p>
                    </div>
                    <div className="col-span-2 bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Total Score</p>
                      <p className="mt-2 text-2xl font-bold text-white">{aptitudeProgress.total_score}</p>
                    </div>
                  </div>
                )}
              </CursorSpotlight>
            </TiltCard>

            <TiltCard className="block">
              <CursorSpotlight className="glass-card p-6 rounded-2xl border border-slate-800 h-full">
                <h3 className="text-base font-bold text-white mb-4">Coding Progress</h3>

                {progressLoading ? (
                  <p className="text-sm text-slate-400">Loading your progress...</p>
                ) : progressError ? (
                  <p className="text-sm text-red-400">Unable to load progress.</p>
                ) : !codingProgress || codingProgress.problems_attempted === 0 ? (
                  <div className="space-y-2">
                    <p className="text-sm text-slate-400">No coding submissions yet</p>
                    <p className="text-xs text-slate-500">No progress yet. Start practicing to see your progress.</p>
                  </div>
                ) : (
                  <div className="grid grid-cols-2 gap-3">
                    <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Problems Attempted</p>
                      <p className="mt-2 text-2xl font-bold text-white">{codingProgress.problems_attempted}</p>
                    </div>
                    <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Completed</p>
                      <p className="mt-2 text-2xl font-bold text-emerald-400">{codingProgress.problems_completed}</p>
                    </div>
                    <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Successful</p>
                      <p className="mt-2 text-2xl font-bold text-indigo-400">{codingProgress.successful_submissions}</p>
                    </div>
                    <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Failed</p>
                      <p className="mt-2 text-2xl font-bold text-rose-400">{codingProgress.failed_submissions}</p>
                    </div>
                    <div className="col-span-2 bg-slate-900/60 rounded-xl p-3 border border-slate-800">
                      <p className="text-[11px] uppercase tracking-wide text-slate-400">Completion</p>
                      <p className="mt-2 text-2xl font-bold text-white">{codingProgress.completion_percentage}%</p>
                    </div>
                  </div>
                )}
              </CursorSpotlight>
            </TiltCard>
          </div>

          {/* Today's Tasks */}
          <TiltCard className="block">
            <CursorSpotlight className="glass-card p-6 rounded-2xl border border-slate-800 h-full">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-base font-bold text-white flex items-center gap-2">
                  <Clock className="w-5 h-5 text-indigo-400" />
                  Today&apos;s Recommended Tasks
                </h3>
              </div>

              {tasks.length === 0 ? (
                <p className="text-sm text-slate-500 text-center py-6">
                  No tasks for today yet. Check back soon.
                </p>
              ) : (
                <div className="space-y-3">
                  {tasks.map((task) => (
                    <div
                      key={task.id}
                      onClick={() => toggleTask(task.id)}
                      className={`p-4 rounded-xl border transition cursor-pointer flex items-center justify-between ${
                        task.completed
                          ? 'bg-emerald-950/20 border-emerald-800/40 opacity-75'
                          : 'bg-slate-900/80 border-slate-800 hover:border-slate-700'
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <div
                          className={`w-5 h-5 rounded-md flex items-center justify-center border ${
                            task.completed
                              ? 'bg-emerald-500 border-emerald-500'
                              : 'border-slate-600'
                          }`}
                        >
                          {task.completed && (
                            <CheckCircle className="w-4 h-4 text-slate-950" />
                          )}
                        </div>
                        <div>
                          <p
                            className={`text-sm font-medium ${
                              task.completed
                                ? 'line-through text-slate-500'
                                : 'text-slate-200'
                            }`}
                          >
                            {task.title}
                          </p>
                          <span className="text-[11px] text-slate-500">
                            {task.category} • {task.duration_minutes} mins
                          </span>
                        </div>
                      </div>
                      <span className="text-xs font-bold text-indigo-400 bg-indigo-500/10 px-2.5 py-1 rounded-md border border-indigo-500/20">
                        +{task.xp_reward} XP
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </CursorSpotlight>
          </TiltCard>

        </main>
      </div>
    </div>
  );
}
