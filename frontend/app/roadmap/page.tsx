'use client';

import React from 'react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { Map, CheckCircle2, Lock, PlayCircle, BookOpen } from 'lucide-react';

const roadmapData = [
  {
    year: 'First Year',
    status: 'completed',
    items: ['Programming Basics (Python/C)', 'Web Basics (HTML/CSS)', 'Git & GitHub Fundamentals'],
  },
  {
    year: 'Second Year',
    status: 'completed',
    items: ['Data Structures & Algorithms', 'Database Systems (SQL & DBMS)', 'Computer Networks & OS'],
  },
  {
    year: 'Third Year',
    status: 'current',
    items: ['Advanced DSA & Competitive Coding', 'System Design Fundamentals', 'Full Stack Development Projects', 'AI Mock Interview Prep'],
  },
  {
    year: 'Final Year',
    status: 'upcoming',
    items: ['Company Specific Test Drills', 'HR & Technical Mock Practice', 'Off-campus Drive Applications'],
  },
];

export default function RoadmapPage() {
  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />

        <main className="p-6 space-y-6">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                <Map className="w-6 h-6 text-indigo-400" />
                Personalized AI Placement Roadmap
              </h2>
              <p className="text-sm text-slate-400 mt-1">Generated specifically for Third Year Computer Science students.</p>
            </div>
          </div>

          <div className="space-y-6">
            {roadmapData.map((stage, idx) => (
              <div
                key={stage.year}
                className={`glass-card p-6 rounded-2xl border ${
                  stage.status === 'current'
                    ? 'border-indigo-500/50 bg-indigo-950/10'
                    : 'border-slate-800'
                }`}
              >
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <span className="text-xs font-bold uppercase tracking-wider text-indigo-400 bg-indigo-500/10 px-3 py-1 rounded-full border border-indigo-500/20">
                      Stage 0{idx + 1}
                    </span>
                    <h3 className="text-lg font-bold text-white">{stage.year} Focus</h3>
                  </div>
                  {stage.status === 'completed' && <span className="text-xs text-emerald-400 font-semibold flex items-center gap-1"><CheckCircle2 className="w-4 h-4"/> Completed</span>}
                  {stage.status === 'current' && <span className="text-xs text-amber-400 font-semibold flex items-center gap-1"><PlayCircle className="w-4 h-4"/> In Active Progress</span>}
                  {stage.status === 'upcoming' && <span className="text-xs text-slate-500 font-semibold flex items-center gap-1"><Lock className="w-4 h-4"/> Locked Stage</span>}
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  {stage.items.map((topic) => (
                    <div key={topic} className="bg-slate-900/80 p-4 rounded-xl border border-slate-800/80 flex items-start gap-3">
                      <BookOpen className="w-5 h-5 text-indigo-400 shrink-0 mt-0.5" />
                      <p className="text-xs font-medium text-slate-200">{topic}</p>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </main>
      </div>
    </div>
  );
}