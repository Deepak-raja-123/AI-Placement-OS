'use client';

import React from 'react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { useStore } from '@/store/authStore';
import { Target, CheckCircle, Clock, Zap, ArrowUpRight, Award, ChevronRight } from 'lucide-react';

export default function DashboardPage() {
  const { user, readiness, tasks, toggleTask } = useStore();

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
                Welcome back, {user?.fullName}! 👋
              </h2>
              <p className="text-sm text-slate-400 mt-1">
                Your target is <span className="text-indigo-400 font-semibold">{user?.dreamCompany}</span> ({user?.dreamPackage}). Keep grinding to reach 85%+ readiness.
              </p>
            </div>
            <div className="glass-card px-4 py-3 rounded-xl border border-indigo-500/30 flex items-center gap-3 z-10">
              <Target className="w-8 h-8 text-indigo-400" />
              <div>
                <p className="text-[10px] uppercase tracking-wider text-slate-400 font-bold">Dream Goal</p>
                <p className="text-sm font-bold text-slate-100">{user?.dreamCompany} • {user?.dreamPackage}</p>
              </div>
            </div>
          </div>

          {/* Readiness Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Overall Score Card */}
            <div className="glass-card p-6 rounded-2xl border border-slate-800 flex flex-col items-center justify-center text-center relative">
              <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider mb-2">Overall Placement Readiness</span>
              <div className="relative w-36 h-36 flex items-center justify-center my-2">
                <svg className="w-full h-full transform -rotate-90">
                  <circle cx="72" cy="72" r="60" stroke="currentColor" strokeWidth="12" className="text-slate-800" fill="transparent" />
                  <circle
                    cx="72"
                    cy="72"
                    r="60"
                    stroke="currentColor"
                    strokeWidth="12"
                    className="text-indigo-500"
                    fill="transparent"
                    strokeDasharray={377}
                    strokeDashoffset={377 - (377 * readiness.overall) / 100}
                    strokeLinecap="round"
                  />
                </svg>
                <span className="absolute text-4xl font-extrabold text-white">{readiness.overall}%</span>
              </div>
              <p className="text-xs text-slate-400 mt-2">
                AI Coach Assessment: <span className="text-emerald-400 font-semibold">On Track for Placement</span>
              </p>
            </div>

            {/* Score Breakdown Breakdown */}
            <div className="lg:col-span-2 glass-card p-6 rounded-2xl border border-slate-800 space-y-3">
              <h3 className="text-sm font-bold text-slate-200 mb-4 uppercase tracking-wider">Skill Assessment Breakdown</h3>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                {[
                  { label: 'Coding DSA', score: readiness.coding, color: 'bg-indigo-500' },
                  { label: 'Communication', score: readiness.communication, color: 'bg-cyan-500' },
                  { label: 'Resume ATS', score: readiness.resume, color: 'bg-emerald-500' },
                  { label: 'Technical', score: readiness.technical, color: 'bg-purple-500' },
                  { label: 'Projects', score: readiness.projects, color: 'bg-amber-500' },
                  { label: 'GitHub Profile', score: readiness.github, color: 'bg-pink-500' },
                  { label: 'LinkedIn', score: readiness.linkedin, color: 'bg-blue-500' },
                  { label: 'Aptitude', score: readiness.aptitude, color: 'bg-rose-500' },
                ].map((item) => (
                  <div key={item.label} className="bg-slate-900/60 p-3 rounded-xl border border-slate-800/80">
                    <div className="flex justify-between items-center text-xs mb-1.5">
                      <span className="text-slate-400">{item.label}</span>
                      <span className="font-bold text-slate-200">{item.score}%</span>
                    </div>
                    <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                      <div className={`h-full ${item.color}`} style={{ width: `${item.score}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Today's Tasks */}
          <div className="glass-card p-6 rounded-2xl border border-slate-800">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <Clock className="w-5 h-5 text-indigo-400" />
                Today&apos;s Recommended Tasks
              </h3>
              <span className="text-xs text-slate-400">Daily Study Hours Goal: {user?.availableDailyHours} Hours</span>
            </div>

            <div className="space-y-3">
              {tasks.map((task) => (
                <div
                  key={task.id}
                  onClick={() => toggleTask(task.id)}
                  className={`p-4 rounded-xl border transition cursor-pointer flex items-center justify-between ${task.completed
                      ? 'bg-emerald-950/20 border-emerald-800/40 opacity-75'
                      : 'bg-slate-900/80 border-slate-800 hover:border-slate-700'
                    }`}
                >
                  <div className="flex items-center gap-3">
                    <div className={`w-5 h-5 rounded-md flex items-center justify-center border ${task.completed ? 'bg-emerald-500 border-emerald-500' : 'border-slate-600'
                      }`}>
                      {task.completed && <CheckCircle className="w-4 h-4 text-slate-950" />}
                    </div>
                    <div>
                      <p className={`text-sm font-medium ${task.completed ? 'line-through text-slate-500' : 'text-slate-200'}`}>
                        {task.title}
                      </p>
                      <span className="text-[11px] text-slate-500">{task.category} • {task.durationMinutes} mins</span>
                    </div>
                  </div>
                  <span className="text-xs font-bold text-indigo-400 bg-indigo-500/10 px-2.5 py-1 rounded-md border border-indigo-500/20">
                    +{task.xpReward} XP
                  </span>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}