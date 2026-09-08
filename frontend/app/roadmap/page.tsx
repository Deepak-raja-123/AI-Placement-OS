'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { Map, CheckCircle2, Lock, PlayCircle, BookOpen, Loader2, AlertCircle } from 'lucide-react';
import { getRoadmap, toggleTopic, RoadmapResponse } from '@/services/roadmap';
import { isAuthenticated } from '@/services/auth';

export default function RoadmapPage() {
  const router = useRouter();
  const [data, setData] = useState<RoadmapResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [toggling, setToggling] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    getRoadmap()
      .then(setData)
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed to load roadmap.';
        if (msg.includes('401')) { router.push('/login'); return; }
        setError(msg);
      })
      .finally(() => setLoading(false));
  }, [router]);

  const handleToggle = async (topicId: string, current: boolean) => {
    setToggling(topicId);
    try {
      await toggleTopic({ topic_id: topicId, completed: !current });
      // Note: backend returns a message but doesn't persist topic state yet — UI toggle is local
    } catch { /* non-critical */ }
    finally { setToggling(null); }
  };

  if (loading) return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar /><div className="flex-1 flex flex-col min-w-0"><Navbar />
        <main className="flex-1 flex items-center justify-center">
          <div className="flex flex-col items-center gap-3 text-slate-400">
            <Loader2 className="w-8 h-8 animate-spin text-indigo-500" />
            <p className="text-sm">Loading your roadmap...</p>
          </div>
        </main>
      </div>
    </div>
  );

  if (error || !data) return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar /><div className="flex-1 flex flex-col min-w-0"><Navbar />
        <main className="flex-1 flex items-center justify-center">
          <div className="flex flex-col items-center gap-3 text-center max-w-sm">
            <AlertCircle className="w-8 h-8 text-red-500" />
            <p className="text-sm text-red-400">{error ?? 'Could not load roadmap.'}</p>
          </div>
        </main>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="p-6 space-y-6">
          <div>
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <Map className="w-6 h-6 text-indigo-400" />
              Personalized AI Placement Roadmap
            </h2>
            <p className="text-sm text-slate-400 mt-1">
              Tailored for <span className="text-indigo-400">{data.year}</span> targeting{' '}
              <span className="text-indigo-400">{data.target_company || 'your dream company'}</span>.
            </p>
          </div>

          <div className="space-y-4">
            {data.milestones.map((milestone, idx) => (
              <div key={milestone.id} className={`glass-card p-6 rounded-2xl border ${
                milestone.status === 'in_progress' ? 'border-indigo-500/50 bg-indigo-950/10' : 'border-slate-800'
              }`}>
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <span className="text-xs font-bold uppercase tracking-wider text-indigo-400 bg-indigo-500/10 px-3 py-1 rounded-full border border-indigo-500/20">
                      Stage 0{idx + 1}
                    </span>
                    <h3 className="text-lg font-bold text-white">{milestone.title}</h3>
                  </div>
                  {milestone.status === 'completed' && <span className="text-xs text-emerald-400 font-semibold flex items-center gap-1"><CheckCircle2 className="w-4 h-4" /> Completed</span>}
                  {milestone.status === 'in_progress' && <span className="text-xs text-amber-400 font-semibold flex items-center gap-1"><PlayCircle className="w-4 h-4" /> In Progress</span>}
                  {milestone.status === 'upcoming' && <span className="text-xs text-slate-500 font-semibold flex items-center gap-1"><Lock className="w-4 h-4" /> Upcoming</span>}
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
                  {milestone.topics.map((topic) => (
                    <button
                      key={topic}
                      onClick={() => handleToggle(topic, false)}
                      disabled={toggling === topic}
                      className="bg-slate-900/80 p-4 rounded-xl border border-slate-800/80 flex items-start gap-3 text-left hover:border-indigo-500/40 transition"
                    >
                      <BookOpen className="w-5 h-5 text-indigo-400 shrink-0 mt-0.5" />
                      <p className="text-xs font-medium text-slate-200">{topic}</p>
                    </button>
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
