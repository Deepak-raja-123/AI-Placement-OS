'use client';

import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { AnimatePresence, motion, useReducedMotion } from 'framer-motion';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { CursorSpotlight } from '@/components/common/CursorSpotlight';
import { TiltCard } from '@/components/common/TiltCard';
import { MagneticButton } from '@/components/common/MagneticButton';
import CodeEditor from '@/components/coding/CodeEditor';
import {
  Code2, Play, Sparkles, Loader2, CheckCircle, XCircle,
  ArrowLeft, Search, ChevronRight, Terminal, AlertCircle, Clock,
} from 'lucide-react';
import {
  getCodingProblems, getCodingProblem, executeCode, reviewCode,
  getSavedCode, saveCodingDraft,
  CodingProblemListItem, CodingProblemDetail,
  CodeExecuteResponse, CodeReviewResponse,
} from '@/services/coding';
import { isAuthenticated } from '@/services/auth';

// ─── Difficulty badge styles ────────────────────────────────
const DIFFICULTY_STYLES: Record<string, string> = {
  Easy:   'bg-emerald-500/10 text-emerald-400 border-emerald-500/30 badge-easy',
  Medium: 'bg-amber-500/10  text-amber-400  border-amber-500/30  badge-medium',
  Hard:   'bg-red-500/10    text-red-400    border-red-500/30    badge-hard',
};

const LANGUAGE_OPTIONS = ['Python', 'C', 'C++', 'Java', 'JavaScript'] as const;
type SupportedLanguage = (typeof LANGUAGE_OPTIONS)[number];

const MONACO_LANGUAGE_MAP: Record<SupportedLanguage, string> = {
  Python: 'python',
  C: 'c',
  'C++': 'cpp',
  Java: 'java',
  JavaScript: 'javascript',
};

const BACKEND_LANGUAGE_MAP: Record<SupportedLanguage, string> = {
  Python: 'python',
  C: 'c',
  'C++': 'cpp',
  Java: 'java',
  JavaScript: 'javascript',
};

const STARTER_CODE_BY_LANGUAGE: Record<SupportedLanguage, string> = {
  Python: '# Write your solution here\n',
  C: `#include <stdio.h>\n\nint main() {\n    // Write your solution here\n\n    return 0;\n}\n`,
  'C++': `#include <iostream>\nusing namespace std;\n\nint main() {\n    // Write your solution here\n\n    return 0;\n}\n`,
  Java: `import java.util.Scanner;\n\npublic class Main {\n    public static void main(String[] args) {\n        // Write your solution here\n    }\n}\n`,
  JavaScript: '// Write your solution here\n',
};

// ─── Framer Motion variant helpers ─────────────────────────

const fadeUp = {
  hidden:  { opacity: 0, y: 14 },
  visible: (i: number = 0) => ({
    opacity: 1, y: 0,
    transition: { delay: i * 0.07, duration: 0.38, ease: 'easeOut' as const },
  }),
};

const slideInRight = {
  hidden:  { opacity: 0, x: 20, scale: 0.98 },
  visible: { opacity: 1, x: 0,  scale: 1,
    transition: { duration: 0.36, ease: 'easeOut' as const },
  },
  exit:    { opacity: 0, x: -18, scale: 0.98,
    transition: { duration: 0.28, ease: 'easeIn' as const },
  },
};

const slideInLeft = {
  hidden:  { opacity: 0, x: -20, scale: 0.98 },
  visible: { opacity: 1, x: 0,   scale: 1,
    transition: { duration: 0.36, ease: 'easeOut' as const },
  },
  exit:    { opacity: 0, x: 18, scale: 0.98,
    transition: { duration: 0.28, ease: 'easeIn' as const },
  },
};

// ─── Runtime counter hook ───────────────────────────────────
function useCountUp(target: number, duration = 900): number {
  const [value, setValue] = useState(0);
  const rafRef = useRef<number>(0);

  useEffect(() => {
    const start = performance.now();
    const step = (now: number) => {
      const pct = Math.min((now - start) / duration, 1);
      // Ease-out cubic
      const ease = 1 - Math.pow(1 - pct, 3);
      setValue(Math.round(target * ease));
      if (pct < 1) rafRef.current = requestAnimationFrame(step);
    };
    rafRef.current = requestAnimationFrame(step);
    return () => cancelAnimationFrame(rafRef.current);
  }, [target, duration]);

  return value;
}

// ─── Animated runtime display ───────────────────────────────
function RuntimeCounter({ value }: { value: number }) {
  const shouldReduce = useReducedMotion();
  const animated = useCountUp(shouldReduce ? value : value);
  return <>{animated}ms</>;
}

// ─── Animated progress bar ──────────────────────────────────
function TestCaseProgress({
  passed, total,
}: {
  passed: number;
  total: number;
}) {
  const pct = total > 0 ? (passed / total) * 100 : 0;
  const isPass = passed === total && total > 0;

  return (
    <div>
      <p className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-1">
        Test Cases
      </p>
      <p className="text-base font-bold text-slate-200 mb-2">
        {passed} / {total}
      </p>
      <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
        <motion.div
          className={`h-full rounded-full ${isPass ? 'bg-emerald-500' : 'bg-red-500'}`}
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 0.65, ease: [0.16, 1, 0.3, 1] }}
        />
      </div>
    </div>
  );
}

// ════════════════════════════════════════════════════════════
// Problem List View
// ════════════════════════════════════════════════════════════

interface ProblemListProps {
  onSelect: (id: string) => void;
}

function ProblemList({ onSelect }: ProblemListProps) {
  const router = useRouter();
  const shouldReduce = useReducedMotion();
  const [problems, setProblems] = useState<CodingProblemListItem[]>([]);
  const [loading, setLoading]   = useState(true);
  const [error, setError]       = useState<string | null>(null);
  const [search, setSearch]     = useState('');
  const [filter, setFilter]     = useState('All');
  // Key changes on filter/search to retrigger card animations
  const [cardKey, setCardKey]   = useState(0);

  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    getCodingProblems()
      .then(setProblems)
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed to load problems.';
        if (msg.includes('401')) { router.push('/login'); return; }
        setError(msg);
      })
      .finally(() => setLoading(false));
  }, [router]);

  const handleFilterChange = (d: string) => {
    setFilter(d);
    setCardKey((k) => k + 1);
  };

  const filtered = problems.filter((p) => {
    const matchesSearch =
      p.title.toLowerCase().includes(search.toLowerCase()) ||
      p.topic.toLowerCase().includes(search.toLowerCase()) ||
      p.company_tags.some((t) => t.toLowerCase().includes(search.toLowerCase()));
    const matchesFilter = filter === 'All' || p.difficulty === filter;
    return matchesSearch && matchesFilter;
  });

  return (
    <main className="p-6 space-y-6 max-w-4xl mx-auto w-full overflow-hidden">
      {/* Header */}
      <motion.div
        custom={0}
        initial={shouldReduce ? false : 'hidden'}
        animate="visible"
        variants={fadeUp}
      >
        <h2 className="text-2xl font-bold text-white flex items-center gap-2">
          <Code2 className="w-6 h-6 text-indigo-400" />
          Coding Practice
        </h2>
        <p className="text-sm text-slate-400 mt-1">
          Select a problem to solve. Real test cases — Accepted / Wrong Answer / Runtime Error.
        </p>
      </motion.div>

      {/* Search + Filter */}
      <motion.div
        custom={1}
        initial={shouldReduce ? false : 'hidden'}
        animate="visible"
        variants={fadeUp}
        className="flex gap-3 flex-wrap"
      >
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setCardKey((k) => k + 1); }}
            placeholder="Search by title, topic or company..."
            className="search-input w-full bg-slate-900 border border-slate-800 rounded-xl pl-10 pr-4 py-2.5 text-sm text-slate-200 focus:outline-none transition-all duration-200"
          />
        </div>
        <div className="flex gap-2">
          {['All', 'Easy', 'Medium', 'Hard'].map((d) => (
            <button
              key={d}
              onClick={() => handleFilterChange(d)}
              className={`filter-btn px-3 py-2 rounded-xl text-xs font-semibold border ${
                filter === d
                  ? 'bg-indigo-500/20 border-indigo-500 text-indigo-300'
                  : 'glass-card border-slate-700 text-slate-400 hover:border-indigo-500/40'
              }`}
            >
              {d}
            </button>
          ))}
        </div>
      </motion.div>

      {/* Loading */}
      {loading && (
        <motion.div
          initial={{ opacity: 0 }} animate={{ opacity: 1 }}
          className="flex items-center gap-3 text-slate-400"
        >
          <Loader2 className="w-5 h-5 animate-spin text-indigo-500" />
          <span className="text-sm">Loading problems...</span>
        </motion.div>
      )}

      {/* Error */}
      {error && (
        <motion.div
          initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}
          className="flex items-start gap-2 px-4 py-3 rounded-xl border border-red-500/30 bg-red-500/10 text-sm text-red-400"
        >
          <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />{error}
        </motion.div>
      )}

      {/* Empty */}
      {!loading && !error && filtered.length === 0 && (
        <motion.div
          initial={{ opacity: 0 }} animate={{ opacity: 1 }}
          className="glass-card p-10 rounded-2xl border border-slate-800 text-center"
        >
          <Code2 className="w-10 h-10 text-slate-600 mx-auto mb-3" />
          <p className="text-slate-400 text-sm">
            {problems.length === 0
              ? 'No problems found. Run: python seed_coding.py'
              : 'No problems match your search.'}
          </p>
        </motion.div>
      )}

      {/* Problem Cards */}
      <motion.div
        custom={2}
        initial={shouldReduce ? false : 'hidden'}
        animate="visible"
        variants={fadeUp}
        className="space-y-3"
      >
        <AnimatePresence mode="popLayout">
          {filtered.map((p, i) => (
            <motion.div
              key={`${cardKey}-${p.id}`}
              custom={i}
              initial={shouldReduce ? false : { opacity: 0, y: 12, scale: 0.99 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, scale: 0.98 }}
              transition={{
                delay: i * 0.055,
                duration: 0.32,
                ease: [0.16, 1, 0.3, 1],
              }}
              className="block"
            >
              <TiltCard className="block h-full">
                <CursorSpotlight className="problem-card glass-card p-5 rounded-2xl border border-slate-800 h-full">
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-2 flex-wrap">
                        <span className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${
                          DIFFICULTY_STYLES[p.difficulty] ?? DIFFICULTY_STYLES.Easy
                        }`}>
                          {p.difficulty}
                        </span>
                        <span className="text-[11px] text-slate-500">{p.topic}</span>
                      </div>
                      <h3 className="text-base font-bold text-slate-200 mb-1">{p.title}</h3>
                      <p className="text-xs text-slate-400 line-clamp-2">{p.description}</p>
                      {p.company_tags.length > 0 && (
                        <div className="flex flex-wrap gap-1.5 mt-2">
                          {p.company_tags.map((tag) => (
                            <span key={tag} className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                              {tag}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                    <MagneticButton className="shrink-0">
                      <button
                        onClick={() => onSelect(p.id)}
                        className="solve-btn flex items-center gap-1.5 px-4 py-2 rounded-xl gradient-button text-white text-xs font-semibold shrink-0"
                        type="button"
                      >
                        Solve <ChevronRight className="btn-arrow w-3.5 h-3.5" />
                      </button>
                    </MagneticButton>
                  </div>
                </CursorSpotlight>
              </TiltCard>
            </motion.div>
          ))}
        </AnimatePresence>
      </motion.div>
    </main>
  );
}

// ════════════════════════════════════════════════════════════
// Problem Editor View
// ════════════════════════════════════════════════════════════

interface ProblemEditorProps {
  problemId: string;
  onBack: () => void;
}

// Run button states
type RunState = 'idle' | 'running' | 'done';

function ProblemEditor({ problemId, onBack }: ProblemEditorProps) {
  const router = useRouter();
  const shouldReduce = useReducedMotion();

  const [problem, setProblem]           = useState<CodingProblemDetail | null>(null);
  const [loadingProblem, setLoadingProblem] = useState(true);
  const [problemError, setProblemError] = useState<string | null>(null);

  const [language, setLanguage] = useState<SupportedLanguage>(() => {
    if (typeof window === 'undefined') return 'Python';
    const stored = window.localStorage.getItem('coding_language');
    if (stored && LANGUAGE_OPTIONS.includes(stored as SupportedLanguage)) {
      return stored as SupportedLanguage;
    }
    return 'Python';
  });
  const [code, setCode] = useState<string>(() => STARTER_CODE_BY_LANGUAGE.Python);
  // Keyed by "<problemId>::<language>" — not just language — so
  // switching between problems that happen to share a language
  // (e.g. two Python problems) doesn't leak one problem's in-memory
  // code onto another.
  const codeByLanguageRef = useRef<Record<string, string>>({});
  const [editorFocused, setEditorFocused] = useState(false);
  const [showHints, setShowHints] = useState(false);
  const [executing, setExecuting]       = useState(false);
  const [reviewing, setReviewing]       = useState(false);
  const [savingDraft, setSavingDraft]   = useState(false);
  const [restoringCode, setRestoringCode] = useState(true);
  const [saveMessage, setSaveMessage]   = useState<string | null>(null);
  const [runState, setRunState]         = useState<RunState>('idle');
  const [execResult, setExecResult]     = useState<CodeExecuteResponse | null>(null);
  const [reviewResult, setReviewResult] = useState<CodeReviewResponse | null>(null);
  const [execError, setExecError]       = useState<string | null>(null);
  // Key to re-trigger result animation on each new result
  const [resultKey, setResultKey]       = useState(0);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      window.localStorage.setItem('coding_language', language);
    }
  }, [language]);

  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    getCodingProblem(problemId)
      .then((p) => {
        setProblem(p);
      })
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed to load problem.';
        if (msg.includes('401')) { router.push('/login'); return; }
        setProblemError(msg);
      })
      .finally(() => setLoadingProblem(false));
  }, [problemId, router]);

  // Tracks the (problemId, language) pair the restore state currently
  // reflects. Uses state, not a ref — react-hooks/refs forbids
  // reading or writing ref.current during render, so the "did this
  // change since last render" comparison has to be plain state.
  const [restoreKey, setRestoreKey] = useState<string | null>(null);
  const currentRestoreKey = `${problemId}::${language}`;

  // React's documented pattern for "adjusting state when a prop
  // changes" (https://react.dev/learn/you-might-not-need-an-effect):
  // compare against the previous value *during render* and call
  // setState conditionally, rather than doing it as the first
  // synchronous statement in an effect. React discards this render
  // and immediately re-renders with the updated state before
  // committing, so there's no extra flicker versus the old
  // effect-based version. codeByLanguageRef is a ref, so the actual
  // cache lookup stays inside the effect below, where ref access is
  // allowed.
  if (currentRestoreKey !== restoreKey) {
    setRestoreKey(currentRestoreKey);
    setRestoringCode(true);
  }

  useEffect(() => {
    let cancelled = false;

    if (!isAuthenticated()) {
      router.push('/login');
      return () => { cancelled = true; };
    }

    const inMemoryCode = codeByLanguageRef.current[currentRestoreKey];
    if (inMemoryCode !== undefined) {
      // Resolve the cache hit as a microtask rather than
      // synchronously at the top of the effect — mirrors how the
      // fetch path below already resolves inside a .then(), which
      // keeps every setState call here reached via an async
      // continuation instead of the effect's synchronous body.
      Promise.resolve().then(() => {
        if (cancelled) return;
        setCode(inMemoryCode);
        setRestoringCode(false);
      });
      return () => { cancelled = true; };
    }

    getSavedCode(problemId, BACKEND_LANGUAGE_MAP[language])
      .then((response) => {
        if (cancelled) return;
        const restoredCode = response.draft?.code ?? STARTER_CODE_BY_LANGUAGE[language];
        setCode(restoredCode);
        codeByLanguageRef.current[currentRestoreKey] = restoredCode;
      })
      .catch((err) => {
        if (cancelled) return;
        const msg = err instanceof Error ? err.message : 'Failed to restore saved code.';
        if (msg.includes('401')) {
          router.push('/login');
          return;
        }
        setExecError(msg);
        const starterCode = STARTER_CODE_BY_LANGUAGE[language];
        setCode(starterCode);
        codeByLanguageRef.current[currentRestoreKey] = starterCode;
      })
      .finally(() => {
        if (!cancelled) setRestoringCode(false);
      });

    return () => { cancelled = true; };
  }, [problemId, language, router, currentRestoreKey]);

  const handleLanguageChange = useCallback((nextLanguage: SupportedLanguage) => {
    if (nextLanguage === language) return;

    setLanguage(nextLanguage);
  }, [language]);

  const handleCodeChange = useCallback((value: string) => {
    setCode(value);
    codeByLanguageRef.current[currentRestoreKey] = value;
  }, [currentRestoreKey]);

  const handleExecute = useCallback(async () => {
    if (!isAuthenticated()) { router.push('/login'); return; }

    const backendLanguage = BACKEND_LANGUAGE_MAP[language];

    setExecuting(true);
    setRunState('running');
    setExecError(null);
    setExecResult(null);
    try {
      const res = await executeCode({ language: backendLanguage, code, problem_id: problemId });
      setExecResult(res);
      setResultKey((k) => k + 1);
      setRunState('done');
      setTimeout(() => setRunState('idle'), 1800);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Execution failed.';
      if (msg.includes('401')) { router.push('/login'); return; }
      setExecError(msg);
      setRunState('idle');
    } finally {
      setExecuting(false);
    }
  }, [language, code, problemId, router]);

  const handleReview = useCallback(async () => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    setReviewing(true);
    setExecError(null);
    setReviewResult(null);
    try {
      const res = await reviewCode({ language: BACKEND_LANGUAGE_MAP[language], code });
      setReviewResult(res);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'AI review failed.';
      if (msg.includes('401')) { router.push('/login'); return; }
      setExecError(msg);
    } finally {
      setReviewing(false);
    }
  }, [language, code, router]);

  const handleSave = useCallback(async () => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    setSavingDraft(true);
    setSaveMessage(null);

    try {
      await saveCodingDraft({
        problem_id: problemId,
        language: BACKEND_LANGUAGE_MAP[language],
        code,
      });
      setSaveMessage('Draft saved successfully.');
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to save draft.';
      if (msg.includes('401')) { router.push('/login'); return; }
      setSaveMessage(msg);
    } finally {
      setSavingDraft(false);
    }
  }, [language, code, problemId, router]);

  // Loading
  if (loadingProblem) return (
    <main className="flex-1 flex items-center justify-center">
      <motion.div
        initial={{ opacity: 0, scale: 0.97 }}
        animate={{ opacity: 1, scale: 1 }}
        className="flex flex-col items-center gap-3 text-slate-400"
      >
        <Loader2 className="w-8 h-8 animate-spin text-indigo-500" />
        <p className="text-sm">Loading problem...</p>
      </motion.div>
    </main>
  );

  // Error
  if (problemError || !problem) return (
    <main className="flex-1 flex items-center justify-center p-6">
      <div className="flex flex-col items-center gap-3 text-center max-w-sm">
        <AlertCircle className="w-8 h-8 text-red-500" />
        <p className="text-sm text-red-400">{problemError ?? 'Problem not found.'}</p>
        <button onClick={onBack} className="mt-2 text-xs text-indigo-400 hover:underline">
          ← Back to problem list
        </button>
      </div>
    </main>
  );

  // Determine result card animation class
  const isAccepted = execResult?.status === 'Accepted';
  const isWrong    = execResult?.status === 'Wrong Answer';
  const isTLE      = execResult?.status === 'Time Limit Exceeded';

  const resultCardClass = isAccepted
    ? 'border-emerald-500/30 result-accepted-glow animate-result-enter'
    : isWrong
      ? 'border-red-500/30 animate-result-shake'
      : isTLE
        ? 'border-orange-500/30 result-tle-glow animate-result-enter'
        : 'border-slate-800 animate-result-enter';

  return (
    <motion.main
      variants={slideInRight}
      initial={shouldReduce ? false : 'hidden'}
      animate="visible"
      exit="exit"
      className="p-6 space-y-5 overflow-y-auto"
    >
      {/* Back + title */}
      <motion.div
        initial={shouldReduce ? false : { opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
        className="flex items-center gap-3"
      >
        <button
          onClick={onBack}
          className="back-btn flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition-colors duration-150"
        >
          <ArrowLeft className="btn-arrow-left w-4 h-4" /> Problems
        </button>
        <span className="text-slate-700">/</span>
        <h2 className="text-lg font-bold text-white">{problem.title}</h2>
        <span className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${
          DIFFICULTY_STYLES[problem.difficulty] ?? DIFFICULTY_STYLES.Easy
        }`}>
          {problem.difficulty}
        </span>
      </motion.div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* ── Left: Problem info ───────────────────────── */}
        <div className="space-y-4">
          <motion.div
            initial={shouldReduce ? false : { opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.06, duration: 0.34, ease: [0.16, 1, 0.3, 1] }}
            className="glass-card p-5 rounded-2xl border border-slate-800"
          >
            <div className="flex items-center gap-2 mb-3 flex-wrap">
              <span className="text-xs font-semibold text-slate-400">{problem.topic}</span>
              {problem.company_tags.map((tag) => (
                <span key={tag} className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                  {tag}
                </span>
              ))}
            </div>
            <div className="flex items-center justify-between gap-3 mb-3">
              <span className="text-xs text-slate-400">XP Reward: <span className="font-semibold text-indigo-300">{problem.xp_reward ?? 10}</span></span>
              <span className="text-xs text-slate-400">{problem.estimated_minutes ?? 20} min</span>
            </div>
            <p className="text-sm text-slate-300 whitespace-pre-line">{problem.description}</p>
          </motion.div>

          {(problem.hints ?? []).length > 0 && (
            <motion.div
              initial={shouldReduce ? false : { opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1, duration: 0.34, ease: [0.16, 1, 0.3, 1] }}
              className="glass-card p-5 rounded-2xl border border-slate-800"
            >
              <div className="flex items-center justify-between gap-3 mb-3">
                <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Hints</h3>
                <button
                  type="button"
                  onClick={() => setShowHints((prev) => !prev)}
                  className="text-[10px] font-semibold text-indigo-300 hover:text-indigo-200"
                >
                  {showHints ? 'Hide' : 'Show'}
                </button>
              </div>
              {showHints && (
                <ul className="space-y-2 text-sm text-slate-300">
                  {(problem.hints ?? []).map((hint, idx) => (
                    <li key={idx} className="flex gap-2">
                      <span className="text-indigo-400">→</span>
                      <span>{hint}</span>
                    </li>
                  ))}
                </ul>
              )}
            </motion.div>
          )}

          {/* Sample test cases */}
          {problem.sample_test_cases.length > 0 && (
            <motion.div
              initial={shouldReduce ? false : { opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1, duration: 0.34, ease: [0.16, 1, 0.3, 1] }}
              className="glass-card p-5 rounded-2xl border border-slate-800"
            >
              <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-4 flex items-center gap-2">
                <Terminal className="w-3.5 h-3.5" /> Sample Test Cases
              </h3>
              <div className="space-y-3">
                {problem.sample_test_cases.map((tc, i) => (
                  <motion.div
                    key={i}
                    initial={shouldReduce ? false : { opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: 0.12 + i * 0.06, duration: 0.28 }}
                    className="bg-slate-900/60 rounded-xl p-3 text-xs font-mono"
                  >
                    <p className="text-slate-500 mb-1">Test Case {i + 1}</p>
                    <p className="text-slate-400">Input:</p>
                    <pre className="text-slate-200 mb-2 whitespace-pre-wrap">{tc.input}</pre>
                    <p className="text-slate-400">Expected Output:</p>
                    <pre className="text-emerald-300 whitespace-pre-wrap">{tc.expected_output}</pre>
                  </motion.div>
                ))}
              </div>
            </motion.div>
          )}
        </div>

        {/* ── Right: Editor + Results ──────────────────── */}
        <div className="space-y-4">
          {/* Language selector */}
          <motion.div
            initial={shouldReduce ? false : { opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.08, duration: 0.3 }}
            className="flex justify-end"
          >
            <div className="flex items-center gap-3">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Language</span>
              <select
                value={language}
                onChange={(e) => handleLanguageChange(e.target.value as SupportedLanguage)}
                className="bg-slate-900 border border-slate-800 rounded-xl px-4 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500 transition-colors duration-200"
              >
                {LANGUAGE_OPTIONS.map((l) => <option key={l} value={l}>{l}</option>)}
              </select>
            </div>
          </motion.div>

          {/* Code editor */}
          <motion.div
            initial={shouldReduce ? false : { opacity: 0, scale: 0.99, y: 8 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ delay: 0.1, duration: 0.38, ease: [0.16, 1, 0.3, 1] }}
            onFocusCapture={() => setEditorFocused(true)}
            onBlurCapture={() => setEditorFocused(false)}
            className={`glass-card rounded-2xl border overflow-hidden transition-all duration-300 ${
              editorFocused ? 'editor-focused-glow' : 'border-slate-800'
            }`}
          >
            <div className="flex items-center justify-between px-4 py-2 border-b border-slate-800 bg-slate-900/60">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">{language}</span>
              <div className="flex gap-2">
                {/* Run button with states */}
                <MagneticButton className="block">
                  <button
                    onClick={handleExecute}
                    disabled={executing || reviewing}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-white text-xs font-semibold disabled:opacity-50 transition-all duration-200 hover:scale-105 hover:shadow-[0_0_12px_rgba(99,102,241,0.35)] active:scale-95 ${
                      runState === 'done' ? 'run-btn-success' : 'gradient-button'
                    }`}
                    type="button"
                  >
                    {runState === 'running' ? (
                      <><Loader2 className="w-3.5 h-3.5 animate-spin" /> Running...</>
                    ) : runState === 'done' ? (
                      <><CheckCircle className="w-3.5 h-3.5" /> Done</>
                    ) : (
                      <><Play className="w-3.5 h-3.5" /> Run</>
                    )}
                  </button>
                </MagneticButton>

                <MagneticButton className="block">
                  <button
                    onClick={handleReview}
                    disabled={executing || reviewing}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg glass-card border border-indigo-500/30 text-indigo-300 text-xs font-semibold disabled:opacity-50 hover:border-indigo-400/60 hover:scale-105 active:scale-95 transition-all duration-200"
                    type="button"
                  >
                    {reviewing ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Sparkles className="w-3.5 h-3.5" />}
                    AI Review
                  </button>
                </MagneticButton>

                <MagneticButton className="block">
                  <button
                    onClick={handleSave}
                    disabled={savingDraft}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-emerald-500/30 bg-emerald-500/10 text-emerald-300 text-xs font-semibold disabled:opacity-50 hover:border-emerald-400/60 hover:scale-105 active:scale-95 transition-all duration-200"
                    type="button"
                  >
                    {savingDraft ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <CheckCircle className="w-3.5 h-3.5" />}
                    Save
                  </button>
                </MagneticButton>
              </div>
            </div>
            <div className="min-h-[420px] relative">
              {restoringCode && (
                <div className="absolute inset-0 z-10 flex items-center justify-center bg-slate-950/80 text-sm text-slate-400">
                  <Loader2 className="mr-2 h-4 w-4 animate-spin text-indigo-500" />
                  Loading saved code...
                </div>
              )}
              <CodeEditor
                value={code}
                onChange={(value) => handleCodeChange(value ?? '')}
                language={MONACO_LANGUAGE_MAP[language]}
              />
            </div>
          </motion.div>

          <AnimatePresence>
            {saveMessage && (
              <motion.div
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -4 }}
                className={`px-4 py-3 rounded-xl border text-sm ${
                  saveMessage.includes('successfully')
                    ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-400'
                    : 'border-red-500/30 bg-red-500/10 text-red-400'
                }`}
              >
                {saveMessage}
              </motion.div>
            )}
          </AnimatePresence>

          {/* Exec error */}
          <AnimatePresence>
            {execError && (
              <motion.div
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -4 }}
                className="px-4 py-3 rounded-xl border border-red-500/30 bg-red-500/10 text-sm text-red-400"
              >
                {execError}
              </motion.div>
            )}
          </AnimatePresence>

          {/* Execution Result */}
          <AnimatePresence mode="wait">
            {execResult && (
              <div
                key={resultKey}
                className={`glass-card p-5 rounded-2xl border ${resultCardClass}`}
              >
                {/* Status row */}
                <div className="flex items-center gap-2 mb-4">
                  {isAccepted ? (
                    <CheckCircle className="animate-icon-pop w-5 h-5 text-emerald-400" />
                  ) : isTLE ? (
                    <Clock className="animate-pulse-once w-5 h-5 text-orange-400" />
                  ) : (
                    <XCircle className={`w-5 h-5 ${
                      execResult.status === 'Unsupported Language'
                        ? 'text-amber-400'
                        : 'text-red-400'
                    }`} />
                  )}
                  <span className={`text-sm font-bold ${
                    isAccepted ? 'text-emerald-400'
                    : isTLE ? 'text-orange-400'
                    : execResult.status === 'Unsupported Language' ? 'text-amber-400'
                    : 'text-red-400'
                  }`}>
                    {execResult.status}
                  </span>
                  {/* Animated runtime */}
                  <span className="text-xs text-slate-500 ml-auto">
                    <RuntimeCounter value={execResult.runtime_ms} />
                  </span>
                </div>

                {/* Test cases + Memory */}
                <div className="grid grid-cols-2 gap-3 mb-4">
                  {/* Test case progress bar */}
                  <div className="bg-slate-900/60 rounded-xl p-3">
                    <TestCaseProgress
                      passed={execResult.test_cases_passed}
                      total={execResult.total_test_cases}
                    />
                  </div>
                  <motion.div
                    initial={shouldReduce ? false : { opacity: 0, y: 6 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.15, duration: 0.3 }}
                    className="bg-slate-900/60 rounded-xl p-3"
                  >
                    <p className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-1">Memory</p>
                    <p className="text-base font-bold text-slate-200">{execResult.memory_mb} MB</p>
                  </motion.div>
                </div>

                {/* stdout */}
                {execResult.stdout && (
                  <motion.div
                    initial={shouldReduce ? false : { opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.1, duration: 0.3 }}
                    className="mb-3"
                  >
                    <p className="text-xs text-slate-500 mb-1 uppercase tracking-wider">Output</p>
                    <pre className="bg-slate-950 rounded-xl p-4 text-xs text-slate-300 font-mono overflow-x-auto whitespace-pre-wrap">
                      {execResult.stdout}
                    </pre>
                  </motion.div>
                )}

                {/* stderr */}
                {execResult.stderr && (
                  <motion.div
                    initial={shouldReduce ? false : { opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.12, duration: 0.3 }}
                  >
                    <p className="text-xs text-red-400 mb-1 uppercase tracking-wider">Error</p>
                    <pre className="bg-red-950/20 border border-red-500/20 rounded-xl p-4 text-xs text-red-300 font-mono overflow-x-auto whitespace-pre-wrap">
                      {execResult.stderr}
                    </pre>
                  </motion.div>
                )}

                {execResult.status === 'Unsupported Language' && (
                  <p className="text-xs text-amber-400 mt-2">{execResult.stderr || 'Language is not supported.'}</p>
                )}
              </div>
            )}
          </AnimatePresence>

          {/* AI Review Result */}
          <AnimatePresence>
            {reviewResult && (
              <motion.div
                initial={shouldReduce ? false : { opacity: 0, y: 10, scale: 0.98 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -6, scale: 0.98 }}
                transition={{ duration: 0.36, ease: [0.16, 1, 0.3, 1] }}
                className="glass-card p-5 rounded-2xl border border-indigo-500/20 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <span className="text-sm font-bold text-indigo-300 flex items-center gap-2">
                    <Sparkles className="animate-sparkle w-4 h-4" /> AI Code Review
                  </span>
                  <span className="text-xs font-bold text-slate-200 bg-indigo-500/10 px-2.5 py-1 rounded-md border border-indigo-500/20">
                    Quality: {reviewResult.code_quality_score}/100
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  {[
                    { label: 'Time Complexity',  val: reviewResult.time_complexity },
                    { label: 'Space Complexity', val: reviewResult.space_complexity },
                  ].map(({ label, val }, i) => (
                    <motion.div
                      key={label}
                      initial={shouldReduce ? false : { opacity: 0, y: 6 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.08 + i * 0.06, duration: 0.28 }}
                      className="bg-slate-900/60 rounded-xl p-3 text-xs"
                    >
                      <p className="text-slate-400 mb-1">{label}</p>
                      <p className="text-slate-200 font-semibold">{val}</p>
                    </motion.div>
                  ))}
                </div>
                <ul className="space-y-1.5">
                  {reviewResult.ai_suggestions.map((s, i) => (
                    <motion.li
                      key={i}
                      initial={shouldReduce ? false : { opacity: 0, x: -6 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.14 + i * 0.09, duration: 0.28 }}
                      className="text-xs text-slate-300 flex gap-2"
                    >
                      <span className="text-indigo-400 shrink-0">→</span>{s}
                    </motion.li>
                  ))}
                </ul>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </motion.main>
  );
}

// ════════════════════════════════════════════════════════════
// Root Page
// ════════════════════════════════════════════════════════════

export default function CodingPage() {
  const [selectedProblemId, setSelectedProblemId] = useState<string | null>(null);
  const shouldReduce = useReducedMotion();

  return (
    <div className="flex h-screen bg-slate-950 relative overflow-hidden">
      {/* Ambient background orbs — purely decorative, CSS-only */}
      <div
        aria-hidden="true"
        className="pointer-events-none fixed top-[-15%] left-[10%] w-[600px] h-[600px] rounded-full bg-indigo-600/[0.035] blur-[120px] ambient-orb-1"
        style={shouldReduce ? { animation: 'none' } : undefined}
      />
      <div
        aria-hidden="true"
        className="pointer-events-none fixed bottom-[-10%] right-[5%] w-[500px] h-[500px] rounded-full bg-purple-600/[0.03] blur-[100px] ambient-orb-2"
        style={shouldReduce ? { animation: 'none' } : undefined}
      />

      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 min-h-0 h-screen relative z-10">
        <Navbar />
        <div className="flex-1 min-h-0 overflow-y-auto">
          <AnimatePresence mode="wait">
          {selectedProblemId === null ? (
            <motion.div
              key="list"
              variants={slideInLeft}
              initial={shouldReduce ? false : 'hidden'}
              animate="visible"
              exit="exit"
              className="flex-1 min-h-0"
            >
              <ProblemList onSelect={setSelectedProblemId} />
            </motion.div>
          ) : (
            <motion.div
              key={`editor-${selectedProblemId}`}
              variants={slideInRight}
              initial={shouldReduce ? false : 'hidden'}
              animate="visible"
              exit="exit"
              className="flex-1 min-h-0"
            >
              <ProblemEditor
                problemId={selectedProblemId}
                onBack={() => setSelectedProblemId(null)}
              />
            </motion.div>
          )}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
}
