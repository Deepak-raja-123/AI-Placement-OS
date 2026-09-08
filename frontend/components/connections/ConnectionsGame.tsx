'use client';

import { useEffect, useState } from 'react';
import { BriefcaseBusiness, CheckCircle2, Clock3, Loader2, MapPin, RotateCcw, Trophy, Users, XCircle, Zap } from 'lucide-react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { Navbar } from '@/components/layout/Navbar';
import { Sidebar } from '@/components/layout/Sidebar';
import { isAuthenticated } from '@/services/auth';
import { completeConnections, ConnectionProfile, ConnectionsTodayResponse, getConnectionsToday } from '@/services/games';
import { useStore } from '@/store/authStore';

function Shell({ children }: { children: React.ReactNode }) {
  return <div className="flex min-h-screen bg-slate-950"><Sidebar /><div className="flex min-w-0 flex-1 flex-col"><Navbar />{children}</div></div>;
}

function ProfileCard({ profile, selected, onSelect }: { profile: ConnectionProfile; selected: boolean; onSelect: () => void }) {
  return <button type="button" onClick={onSelect} className={`rounded-2xl border p-5 text-left transition ${selected ? 'border-cyan-400 bg-cyan-400/10 shadow-lg shadow-cyan-950/40' : 'border-slate-800 bg-slate-900/70 hover:border-cyan-400/50'}`}>
    <div className="flex items-start justify-between gap-3"><div><p className="text-lg font-bold text-white">{profile.name}</p><p className="mt-1 text-sm text-cyan-300">{profile.role}</p></div>{selected ? <CheckCircle2 className="h-5 w-5 shrink-0 text-cyan-300" /> : <Users className="h-5 w-5 shrink-0 text-slate-600" />}</div>
    <div className="mt-4 space-y-2 text-xs text-slate-400"><p><BriefcaseBusiness className="mr-2 inline h-3.5 w-3.5 text-slate-500" />{profile.industry}</p><p><MapPin className="mr-2 inline h-3.5 w-3.5 text-slate-500" />{profile.location}</p><p className="leading-relaxed"><span className="text-slate-500">Skills:</span> {profile.skills.join(', ')}</p><p className="leading-relaxed"><span className="text-slate-500">Goal:</span> {profile.career_goal}</p></div>
  </button>;
}

export default function ConnectionsGame() {
  const router = useRouter();
  const setXp = useStore((state) => state.setXp);
  const [challenge, setChallenge] = useState<ConnectionsTodayResponse | null>(null);
  const [selected, setSelected] = useState<string[]>([]);
  const [result, setResult] = useState<Awaited<ReturnType<typeof completeConnections>> | null>(null);
  const [startedAt, setStartedAt] = useState(0);
  const [elapsed, setElapsed] = useState(0);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true); setError('');
    try { const data = await getConnectionsToday(); setChallenge(data); setResult(null); setSelected([]); setStartedAt(Date.now()); } catch (err) { setError(err instanceof Error ? err.message : 'Unable to load challenge.'); } finally { setLoading(false); }
  };

  useEffect(() => { if (!isAuthenticated()) { router.push('/login'); return; } void load(); }, [router]);
  useEffect(() => { if (!startedAt || result || challenge?.already_completed) return; const timer = window.setInterval(() => setElapsed(Math.floor((Date.now() - startedAt) / 1000)), 1000); return () => window.clearInterval(timer); }, [startedAt, result, challenge?.already_completed]);

  const submit = async () => {
    if (!challenge || selected.length !== 3 || submitting) return;
    setSubmitting(true); setError('');
    try { const response = await completeConnections({ challenge_id: challenge.challenge_id, selected_profile_ids: selected, duration_seconds: Math.floor((Date.now() - startedAt) / 1000), attempt_id: crypto.randomUUID() }); setResult(response); setXp(response.total_xp); } catch (err) { setError(err instanceof Error ? err.message : 'Unable to save your result.'); } finally { setSubmitting(false); }
  };

  if (loading) return <Shell><main className="flex flex-1 items-center justify-center"><Loader2 className="h-8 w-8 animate-spin text-cyan-300" /></main></Shell>;
  if (error && !challenge) return <Shell><main className="mx-auto w-full max-w-3xl p-8 text-center text-rose-300">{error}</main></Shell>;
  if (!challenge) return null;
  if (challenge.already_completed && challenge.result) return <Shell><Result result={challenge.result} onPlayAgain={load} already /></Shell>;
  if (result) return <Shell><Result result={result} onPlayAgain={load} /></Shell>;

  return <Shell><main className="mx-auto w-full max-w-6xl space-y-6 p-5 sm:p-8"><div className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-xs font-bold uppercase tracking-[0.22em] text-cyan-300">Connection Challenge</p><h1 className="mt-2 text-3xl font-bold text-white">Build your next professional circle</h1><p className="mt-2 max-w-2xl text-sm leading-relaxed text-slate-400">{challenge.prompt}</p></div><div className="flex items-center gap-2 text-sm text-slate-400"><Clock3 className="h-4 w-4 text-cyan-300" /> {elapsed}s</div></div><div className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-900/60 px-4 py-3 text-sm"><span className="text-slate-400">Select exactly three profiles</span><span className="font-semibold text-cyan-300">{selected.length} / 3 selected</span></div><div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">{challenge.profiles.map((profile) => <ProfileCard key={profile.id} profile={profile} selected={selected.includes(profile.id)} onSelect={() => setSelected((current) => current.includes(profile.id) ? current.filter((id) => id !== profile.id) : current.length < 3 ? [...current, profile.id] : current)} />)}</div>{error && <p className="text-sm text-rose-300">{error}</p>}<div className="flex flex-wrap items-center justify-between gap-3"><Link href="/games" className="text-sm text-slate-400 hover:text-white">Back to Games</Link><button type="button" disabled={selected.length !== 3 || submitting} onClick={submit} className="inline-flex items-center gap-2 rounded-xl bg-cyan-400 px-5 py-3 text-sm font-bold text-slate-950 disabled:cursor-not-allowed disabled:opacity-40"><Zap className="h-4 w-4" />{submitting ? 'Saving result...' : 'Submit matches'}</button></div></main></Shell>;
}

function Result({ result, onPlayAgain, already = false }: { result: { score: number; accuracy?: number; correct_answers?: number; wrong_answers?: number; xp_earned: number; total_xp?: number; won: boolean; }; onPlayAgain: () => void; already?: boolean }) {
  return <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col justify-center p-5 sm:p-8"><section className="rounded-2xl border border-slate-800 bg-slate-900/80 p-8"><div className="text-center"><Trophy className="mx-auto h-12 w-12 text-amber-300" /><p className="mt-4 text-xs font-bold uppercase tracking-[0.22em] text-cyan-300">{already ? 'Challenge complete' : result.won ? 'Strong match' : 'Keep building'}</p><h1 className="mt-2 text-3xl font-bold text-white">{result.score} / 100</h1></div><div className="mt-8 grid grid-cols-2 gap-3 sm:grid-cols-4"><Metric icon={<Trophy />} label="Accuracy" value={`${result.accuracy ?? result.score}%`} /><Metric icon={<CheckCircle2 />} label="Correct" value={result.correct_answers ?? 0} /><Metric icon={<XCircle />} label="Wrong" value={result.wrong_answers ?? 0} /><Metric icon={<Zap />} label="XP earned" value={`+${result.xp_earned}`} /></div><div className="mt-8 flex flex-wrap gap-3"><button type="button" onClick={onPlayAgain} className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl bg-cyan-400 px-4 py-3 text-sm font-bold text-slate-950"><RotateCcw className="h-4 w-4" /> Play Again</button><Link href="/games/leaderboard" className="flex-1 rounded-xl border border-slate-700 px-4 py-3 text-center text-sm font-semibold text-slate-300">Leaderboard</Link></div></section></main>;
}

function Metric({ icon, label, value }: { icon: React.ReactNode; label: string; value: string | number }) { return <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-3 text-center"><span className="inline-flex h-5 w-5 text-cyan-300">{icon}</span><p className="mt-1 font-bold text-white">{value}</p><p className="text-xs text-slate-500">{label}</p></div>; }
