'use client';

/**
 * HintCard — AI-powered aptitude hint component.
 *
 * Displays a "Get AI Hint" button that calls the backend hint endpoint
 * (which in turn calls Gemini). The correct answer is NEVER exposed here;
 * all answer logic lives on the backend.
 *
 * Props:
 *   question       — current question text
 *   options        — answer options array
 *   category       — question category string
 *   difficulty     — optional difficulty string
 *   selectedAnswer — the option the user currently has selected (may be null)
 *   onFetch        — async function to call the hint API, injected so this
 *                    component has no direct knowledge of the API URL
 *   disabled       — true after the answer has been submitted (quiz phase over)
 */

import React, { useCallback, useState } from 'react';
import { AlertCircle, ArrowRight, Lightbulb, Loader2, RefreshCw, Sparkles } from 'lucide-react';
import { cn } from '@/lib/utils';
import { AptitudeHintRequest, AptitudeHintResponse } from '@/services/aptitude';

// Maximum hints allowed per question
const MAX_HINTS = 3;

interface HintCardProps {
  question: string;
  options: string[];
  category: string;
  difficulty?: string | null;
  selectedAnswer?: string | null;
  onFetch: (req: AptitudeHintRequest) => Promise<AptitudeHintResponse>;
  disabled?: boolean;
}

type HintState = 'idle' | 'loading' | 'ready' | 'error' | 'exhausted';

export function HintCard({
  question,
  options,
  category,
  difficulty,
  selectedAnswer,
  onFetch,
  disabled = false,
}: HintCardProps) {
  const [hintState, setHintState] = useState<HintState>('idle');
  const [hint, setHint] = useState<AptitudeHintResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string>('');
  const [hintsUsed, setHintsUsed] = useState(0);

  const fetchHint = useCallback(async () => {
    if (hintsUsed >= MAX_HINTS) {
      setHintState('exhausted');
      return;
    }

    setHintState('loading');
    setErrorMsg('');

    try {
      const result = await onFetch({
        question,
        options,
        category,
        difficulty: difficulty ?? null,
        selected_answer: selectedAnswer ?? null,
      });
      setHint(result);
      setHintsUsed((n) => n + 1);
      setHintState('ready');
    } catch (err) {
      const msg =
        err instanceof Error ? err.message : 'AI hints are temporarily unavailable.';
      setErrorMsg(msg);
      setHintState('error');
    }
  }, [question, options, category, difficulty, selectedAnswer, onFetch, hintsUsed]);

  // ── Idle: just a button ───────────────────────────────────────────────────
  if (hintState === 'idle') {
    return (
      <div className="px-5 pb-4">
        <button
          onClick={fetchHint}
          disabled={disabled}
          className={cn(
            'flex items-center gap-2 rounded-xl border px-4 py-2 text-sm font-medium transition-all duration-150',
            'focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 focus-visible:ring-offset-1 focus-visible:ring-offset-slate-950',
            disabled
              ? 'cursor-not-allowed border-slate-800 bg-transparent text-slate-600'
              : 'border-indigo-500/30 bg-indigo-500/8 text-indigo-300 hover:border-indigo-400/50 hover:bg-indigo-500/12 hover:text-indigo-200',
          )}
          aria-label="Get an AI hint for this question"
        >
          <Lightbulb className="h-4 w-4" />
          Get AI Hint
        </button>
      </div>
    );
  }

  // ── Loading skeleton ──────────────────────────────────────────────────────
  if (hintState === 'loading') {
    return (
      <div className="mx-5 mb-4 rounded-xl border border-indigo-500/20 bg-indigo-950/20 px-4 py-4">
        <div className="flex items-center gap-2 text-indigo-300">
          <Loader2 className="h-4 w-4 animate-spin" />
          <span className="text-sm font-medium">AI is thinking…</span>
        </div>
        {/* Skeleton lines */}
        <div className="mt-3 space-y-2">
          <div className="h-3 w-full animate-pulse rounded bg-slate-800/70" />
          <div className="h-3 w-5/6 animate-pulse rounded bg-slate-800/70" />
          <div className="h-3 w-4/6 animate-pulse rounded bg-slate-800/70" />
        </div>
      </div>
    );
  }

  // ── Error ─────────────────────────────────────────────────────────────────
  if (hintState === 'error') {
    return (
      <div className="mx-5 mb-4 rounded-xl border border-rose-500/25 bg-rose-950/15 px-4 py-3.5">
        <div className="flex items-start gap-2">
          <AlertCircle className="mt-0.5 h-4 w-4 flex-shrink-0 text-rose-400" />
          <div className="flex-1">
            <p className="text-sm font-medium text-rose-300">Hint unavailable</p>
            <p className="mt-0.5 text-xs text-rose-400/70">
              {errorMsg || 'AI hints are temporarily unavailable. Please try again.'}
            </p>
          </div>
        </div>
        {!disabled && (
          <button
            onClick={fetchHint}
            className="mt-3 flex items-center gap-1.5 text-xs font-medium text-slate-400 transition hover:text-slate-200"
          >
            <RefreshCw className="h-3 w-3" />
            Try again
          </button>
        )}
      </div>
    );
  }

  // ── Exhausted ─────────────────────────────────────────────────────────────
  if (hintState === 'exhausted') {
    return (
      <div className="mx-5 mb-4">
        {hint && <HintContent hint={hint} />}
        <p className="mt-3 text-center text-xs text-slate-500">
          You&apos;ve used all {MAX_HINTS} hints for this question. Try solving it now!
        </p>
      </div>
    );
  }

  // ── Ready: show hint ──────────────────────────────────────────────────────
  return (
    <div className="mx-5 mb-4 space-y-3">
      <HintContent hint={hint!} />

      {/* Footer: hint counter + another hint button */}
      <div className="flex items-center justify-between">
        <span className="text-xs text-slate-600">
          {hintsUsed}/{MAX_HINTS} hints used
        </span>
        {hintsUsed < MAX_HINTS && !disabled ? (
          <button
            onClick={fetchHint}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700/60 bg-slate-800/40 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-indigo-400/40 hover:text-indigo-300"
            aria-label="Request another AI hint"
          >
            <Sparkles className="h-3 w-3" />
            Get Another Hint
          </button>
        ) : !disabled && hintsUsed >= MAX_HINTS ? (
          <span className="text-xs text-slate-600">No more hints</span>
        ) : null}
      </div>
    </div>
  );
}

// ─── Internal: renders the hint content ──────────────────────────────────────
function HintContent({ hint }: { hint: AptitudeHintResponse }) {
  return (
    <div className="rounded-xl border border-indigo-500/25 bg-indigo-950/25 px-4 py-4">
      {/* Header */}
      <div className="mb-3 flex items-center gap-2">
        <div className="flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-md bg-indigo-500/20">
          <Lightbulb className="h-3.5 w-3.5 text-indigo-300" />
        </div>
        <span className="text-sm font-semibold text-indigo-200">AI Hint</span>
      </div>

      {/* Hint text */}
      <p className="text-sm leading-relaxed text-slate-200">{hint.hint}</p>

      {/* Concept + next step */}
      <div className="mt-3 space-y-2 border-t border-indigo-500/15 pt-3">
        {hint.concept && (
          <div className="flex items-baseline gap-2">
            <span className="w-20 flex-shrink-0 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Concept
            </span>
            <span className="text-sm font-medium text-indigo-300">{hint.concept}</span>
          </div>
        )}
        {hint.next_step && (
          <div className="flex items-start gap-2">
            <ArrowRight className="mt-0.5 h-3.5 w-3.5 flex-shrink-0 text-indigo-400" />
            <span className="text-xs leading-relaxed text-slate-400">{hint.next_step}</span>
          </div>
        )}
      </div>
    </div>
  );
}
