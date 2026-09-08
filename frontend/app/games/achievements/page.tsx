'use client';
import { useEffect, useState } from 'react';
import { ArrowLeft, Check, Lock, Loader2, Trophy } from 'lucide-react';
import Link from 'next/link';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { getGameAchievements, GameAchievement } from '@/services/games';

export default function AchievementsPage() {
  const [items, setItems] = useState<GameAchievement[] | null>(null);
  const [error, setError] = useState('');
  useEffect(() => { getGameAchievements().then(setItems).catch(() => setError('Unable to load achievements.')); }, []);
  return <Shell><main className="mx-auto w-full max-w-5xl space-y-6 p-5 sm:p-8"><Link href="/games" className="inline-flex items-center gap-2 text-sm text-slate-400"><ArrowLeft className="h-4 w-4" /> Games</Link><header><p className="text-xs uppercase tracking-[0.24em] text-amber-300">Milestones</p><h1 className="mt-2 text-3xl font-bold text-white">Achievements</h1><p className="mt-2 text-slate-400">Earn recognition by completing real placement challenges.</p></header>{items === null && !error ? <Loader2 className="h-7 w-7 animate-spin text-cyan-300" /> : error ? <p className="text-rose-300">{error}</p> : <div className="grid gap-4 sm:grid-cols-2">{items?.map((item) => <article key={item.id} className={`rounded-2xl border p-5 ${item.unlocked ? 'border-amber-400/30 bg-amber-950/20' : 'border-slate-800 bg-slate-900/50'}`}><div className="flex items-start justify-between"><Trophy className={item.unlocked ? 'text-amber-300' : 'text-slate-600'} /><span className={`inline-flex items-center gap-1 text-xs ${item.unlocked ? 'text-emerald-300' : 'text-slate-500'}`}>{item.unlocked ? <Check className="h-3 w-3" /> : <Lock className="h-3 w-3" />}{item.unlocked ? 'Unlocked' : 'Locked'}</span></div><h2 className="mt-5 font-bold text-white">{item.title}</h2><p className="mt-1 text-sm text-slate-400">{item.description}</p>{item.unlocked_at && <p className="mt-3 text-xs text-slate-500">Unlocked {new Date(item.unlocked_at).toLocaleDateString()}</p>}</article>)}</div>}</main></Shell>;
}
function Shell({ children }: { children: React.ReactNode }) { return <div className="flex min-h-screen bg-slate-950"><Sidebar /><div className="flex min-w-0 flex-1 flex-col"><Navbar />{children}</div></div>; }