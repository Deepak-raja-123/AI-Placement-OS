'use client';

import { useEffect, useMemo, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { AlertCircle, Check, Gamepad2, Loader2, Play, RotateCcw, Trophy, Zap } from 'lucide-react';
import { Navbar } from '@/components/layout/Navbar';
import { Sidebar } from '@/components/layout/Sidebar';
import { isAuthenticated } from '@/services/auth';
import { getGames, submitGameResult, GameDefinition, GamesResponse } from '@/services/games';
import { useStore } from '@/store/authStore';

type Question = { prompt: string; options: string[]; answer: string };

const QUESTIONS: Record<string, Question[]> = {
  'code-recall': [
    { prompt: 'What does a stack follow?', options: ['FIFO', 'LIFO', 'Random access', 'Priority order'], answer: 'LIFO' },
    { prompt: 'Which structure gives average O(1) key lookup?', options: ['Array', 'Linked list', 'Hash map', 'Binary tree'], answer: 'Hash map' },
    { prompt: 'What does a base case prevent in recursion?', options: ['Sorting', 'Infinite calls', 'Memory allocation', 'Compilation'], answer: 'Infinite calls' },
    { prompt: 'Which value represents an empty pointer in C?', options: ['void', 'NULL', 'empty', 'None'], answer: 'NULL' },
    { prompt: 'Binary search requires data to be...', options: ['Hashed', 'Random', 'Sorted', 'Duplicated'], answer: 'Sorted' },
  ],
  'aptitude-blitz': [
    { prompt: '25% of 240 is...', options: ['40', '50', '60', '80'], answer: '60' },
    { prompt: 'If 3 pens cost 45, 7 pens cost...', options: ['90', '95', '105', '120'], answer: '105' },
    { prompt: 'The next prime after 17 is...', options: ['18', '19', '21', '23'], answer: '19' },
    { prompt: 'A train covers 120 km in 2 hours. Its speed is...', options: ['40 km/h', '50 km/h', '60 km/h', '80 km/h'], answer: '60 km/h' },
    { prompt: 'The average of 8 and 14 is...', options: ['10', '11', '12', '22'], answer: '11' },
  ],
  'interview-sprint': [
    { prompt: 'When you do not know an answer, you should...', options: ['Guess confidently', 'Stay silent', 'Explain your approach and be honest', 'Change the topic'], answer: 'Explain your approach and be honest' },
    { prompt: 'A strong STAR answer starts with...', options: ['The result', 'The situation', 'A question', 'A joke'], answer: 'The situation' },
    { prompt: 'The best response to feedback is to...', options: ['Defend every choice', 'Thank them and describe an action', 'Ignore it', 'Blame the deadline'], answer: 'Thank them and describe an action' },
    { prompt: 'For a team disagreement, first...', options: ['Escalate immediately', 'Listen and align on the goal', 'Pick the loudest view', 'Stop contributing'], answer: 'Listen and align on the goal' },
    { prompt: 'A concise introduction should mention...', options: ['Your whole biography', 'Role-relevant strengths and evidence', 'Only your marks', 'Your salary expectation'], answer: 'Role-relevant strengths and evidence' },
  ],
};

const ICONS = [Trophy, Zap, Gamepad2];

export default function GamesPage() {
  const router = useRouter();
  const setXp = useStore((state) => state.setXp);
  const [data, setData] = useState<GamesResponse | null>(null);
  const [selected, setSelected] = useState<GameDefinition | null>(null);
  const [questionIndex, setQuestionIndex] = useState(0);
  const [score, setScore] = useState(0);
  const [startedAt, setStartedAt] = useState(0);
  const [answer, setAnswer] = useState<string | null>(null);
  const [result, setResult] = useState<Awaited<ReturnType<typeof submitGameResult>> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const questions = useMemo(() => selected ? QUESTIONS[selected.id] : [], [selected]);
  const current = questions[questionIndex];

  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    getGames().then(setData).catch((err) => setError(err instanceof Error ? err.message : 'Unable to load games.')).finally(() => setLoading(false));
  }, [router]);

  const startGame = (game: GameDefinition) => {
    // eslint-disable-next-line react-hooks/purity
    setSelected(game); setQuestionIndex(0); setScore(0); setAnswer(null); setResult(null); setStartedAt(Date.now());
  };

  const chooseAnswer = async (choice: string) => {
    if (answer || !selected || !current) return;
    const nextScore = score + (choice === current.answer ? 1 : 0);
    setAnswer(choice); setScore(nextScore);
    if (questionIndex === questions.length - 1) {
      try {
        // eslint-disable-next-line react-hooks/purity
        const response = await submitGameResult({ game_type: selected.id, score: nextScore, max_score: selected.max_score, duration_ms: Date.now() - startedAt, attempt_id: crypto.randomUUID() });
        setResult(response); setXp(response.total_xp);
        setData((previous) => previous ? { ...previous, stats: { ...previous.stats, total_played: previous.stats.total_played + 1, best_score: Math.max(previous.stats.best_score, nextScore), xp: response.total_xp }, history: [{ ...response, duration_ms: Date.now() - startedAt }, ...previous.history].slice(0, 10) } : previous);
      } catch (err) { setError(err instanceof Error ? err.message : 'Unable to save your result.'); }
    }
  };

  if (loading) return <Shell><Loader2 className="w-8 h-8 animate-spin text-cyan-400" /></Shell>;
  if (error && !data) return <Shell><AlertCircle className="w-8 h-8 text-red-400" /><p className="text-sm text-red-300">{error}</p></Shell>;

  return <Shell>
    <main className="p-6 max-w-6xl mx-auto w-full space-y-6">
      <section className="relative overflow-hidden rounded-2xl border border-cyan-400/20 bg-gradient-to-br from-cyan-950/70 via-slate-900/80 to-indigo-950/70 p-7">
        <div className="relative z-10 max-w-2xl"><p className="text-xs uppercase tracking-[0.24em] text-cyan-300">Skill arcade</p><h1 className="mt-2 text-3xl font-bold text-white">Play sharp. Place smarter.</h1><p className="mt-2 text-sm text-slate-300">Short rounds for the moments that matter in coding screens, aptitude tests, and interviews.</p></div>
        <Gamepad2 className="absolute right-10 top-8 h-28 w-28 text-cyan-300/10" />
      </section>

      {!selected ? <>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">{data?.games.filter((g) => g.id !== 'connections').map((game, index) => { const Icon = ICONS[index % ICONS.length]; return <button key={game.id} onClick={() => startGame(game)} className="glass-card rounded-2xl border border-slate-800 p-5 text-left transition hover:-translate-y-1 hover:border-cyan-400/50"><div className="flex items-start justify-between"><span className="rounded-xl bg-cyan-400/10 p-3 text-cyan-300"><Icon className="h-5 w-5" /></span><span className="text-xs text-amber-300">Up to +{game.xp_cap} XP</span></div><h2 className="mt-5 text-lg font-bold text-white">{game.title}</h2><p className="mt-1 min-h-10 text-sm text-slate-400">{game.description}</p><span className="mt-5 inline-flex items-center gap-2 text-sm font-semibold text-cyan-300"><Play className="h-4 w-4" /> Start round</span></button>; })}</div>
        {/* ── Connections daily puzzle card ── */}
        <Link href="/games/connections" className="group glass-card block rounded-2xl border border-indigo-500/30 bg-gradient-to-br from-indigo-950/40 to-purple-950/40 p-5 transition hover:-translate-y-1 hover:border-indigo-400/60 hover:shadow-lg hover:shadow-indigo-500/10">
          <div className="flex items-start justify-between">
            <span className="rounded-xl bg-indigo-400/15 p-3 text-indigo-300"><Gamepad2 className="h-5 w-5" /></span>
            <span className="text-xs text-amber-300">Up to +75 XP · Daily</span>
          </div>
          <h2 className="mt-5 text-lg font-bold text-white">Connection Challenge</h2>
          <p className="mt-1 min-h-10 text-sm text-slate-400">Choose the professionals who can move your career forward.</p>
          <span className="mt-5 inline-flex items-center gap-2 text-sm font-semibold text-indigo-300 group-hover:text-indigo-200"><Play className="h-4 w-4" /> Play today&apos;s puzzle</span>
        </Link>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3"><Stat label="Rounds played" value={data?.stats.total_played ?? 0} /><Stat label="Best round" value={`${data?.stats.best_score ?? 0}/5`} /><Stat label="Current XP" value={data?.stats.xp ?? 0} /></div>
        {!!data?.history.length && <section><h2 className="mb-3 text-sm font-bold uppercase tracking-wider text-slate-400">Recent rounds</h2><div className="divide-y divide-slate-800 rounded-2xl border border-slate-800 bg-slate-900/50">{data.history.map((item) => <div key={item.id} className="flex items-center justify-between px-4 py-3 text-sm"><span className="text-slate-300">{data.games.find((game) => game.id === item.game_type)?.title ?? item.game_type}</span><span className="font-semibold text-cyan-300">{item.score}/{item.max_score} <span className="ml-3 text-amber-300">+{item.xp_earned} XP</span></span></div>)}</div></section>}
      </> : result ? <section className="mx-auto max-w-xl rounded-2xl border border-emerald-400/30 bg-emerald-950/20 p-8 text-center"><Trophy className="mx-auto h-12 w-12 text-amber-300" /><p className="mt-4 text-xs uppercase tracking-widest text-emerald-300">Round complete</p><h2 className="mt-2 text-3xl font-bold text-white">{result.score}/{result.max_score}</h2><p className="mt-2 text-sm text-slate-400">You earned <span className="font-semibold text-amber-300">+{result.xp_earned} XP</span>.</p><button onClick={() => setSelected(null)} className="gradient-button mt-6 inline-flex items-center gap-2 rounded-xl px-5 py-3 text-sm font-semibold text-white"><RotateCcw className="h-4 w-4" /> Back to arcade</button></section> : <section className="mx-auto max-w-2xl"><div className="mb-5 flex items-center justify-between"><div><p className="text-xs uppercase tracking-wider text-cyan-300">{selected.skill}</p><h2 className="text-2xl font-bold text-white">{selected.title}</h2></div><span className="text-sm text-slate-400">{questionIndex + 1} / {questions.length}</span></div><div className="mb-6 h-1.5 rounded-full bg-slate-800"><div className="h-full rounded-full bg-cyan-400 transition-all" style={{ width: `${((questionIndex + (answer ? 1 : 0)) / questions.length) * 100}%` }} /></div><div className="glass-card rounded-2xl border border-slate-800 p-6"><p className="text-lg font-semibold leading-relaxed text-white">{current?.prompt}</p><div className="mt-6 grid gap-3 sm:grid-cols-2">{current?.options.map((option) => <button key={option} onClick={() => chooseAnswer(option)} className={`rounded-xl border px-4 py-3 text-left text-sm transition ${answer === option ? option === current.answer ? 'border-emerald-400 bg-emerald-400/10 text-emerald-200' : 'border-rose-400 bg-rose-400/10 text-rose-200' : 'border-slate-700 bg-slate-900/60 text-slate-300 hover:border-cyan-400/50'}`}>{answer && option === current.answer && <Check className="mr-2 inline h-4 w-4" />}{option}</button>)}</div></div>{answer && questionIndex < questions.length - 1 && <button onClick={() => { setQuestionIndex((index) => index + 1); setAnswer(null); }} className="gradient-button mt-5 rounded-xl px-5 py-3 text-sm font-semibold text-white">Next question</button>}</section>}
      {error && data && <p className="text-center text-sm text-red-300">{error}</p>}
    </main>
  </Shell>;
}

function Shell({ children }: { children: React.ReactNode }) { return <div className="flex min-h-screen bg-slate-950"><Sidebar /><div className="flex min-w-0 flex-1 flex-col"><Navbar />{children}</div></div>; }
function Stat({ label, value }: { label: string; value: string | number }) { return <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4"><p className="text-xs text-slate-500">{label}</p><p className="mt-1 text-xl font-bold text-white">{value}</p></div>; }