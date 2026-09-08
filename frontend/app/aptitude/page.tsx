'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import {
  AlertCircle,
  BrainCircuit,
  CheckCircle2,
  ChevronRight,
  Flag,
  Loader2,
  RotateCcw,
  XCircle,
} from 'lucide-react';
import {
  getDailyQuiz,
  submitAptitudeAnswer,
  saveAptitudeAnswer,
  getAptitudeHint,
  AptitudeAnswerResponse,
  AptitudeQuestion,
  AptitudeQuizResponse,
} from '@/services/aptitude';
import { isAuthenticated } from '@/services/auth';
import { cn } from '@/lib/utils';
import { HintCard } from '@/components/aptitude/HintCard';

// ─── Option letter helper ────────────────────────────────────────────────────
const OPTION_LABELS = ['A', 'B', 'C', 'D'] as const;

// ─── Difficulty badge colour mapping ─────────────────────────────────────────
function difficultyClass(diff?: string) {
  const d = (diff ?? '').toLowerCase();
  if (d === 'easy') return 'bg-emerald-500/15 text-emerald-300 border-emerald-500/25';
  if (d === 'hard') return 'bg-rose-500/15 text-rose-300 border-rose-500/25';
  return 'bg-amber-500/15 text-amber-300 border-amber-500/25'; // medium / default
}

// ─── Shell ────────────────────────────────────────────────────────────────────
function Shell({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <Navbar />
        {children}
      </div>
    </div>
  );
}

// ─── Loading screen ───────────────────────────────────────────────────────────
function LoadingScreen() {
  return (
    <Shell>
      <main className="flex flex-1 items-center justify-center">
        <div className="flex flex-col items-center gap-3 text-slate-400">
          <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
          <p className="text-sm">Loading today&apos;s quiz…</p>
        </div>
      </main>
    </Shell>
  );
}

// ─── Error screen ─────────────────────────────────────────────────────────────
function ErrorScreen({ message }: { message: string }) {
  return (
    <Shell>
      <main className="flex flex-1 items-center justify-center p-6">
        <div className="flex flex-col items-center gap-3 text-center">
          <AlertCircle className="h-8 w-8 text-rose-400" />
          <p className="text-sm text-rose-400">{message}</p>
        </div>
      </main>
    </Shell>
  );
}

// ─── Quiz complete screen ──────────────────────────────────────────────────────
function QuizCompleteScreen({
  answeredCount,
  correctCount,
  onRetry,
}: {
  answeredCount: number;
  correctCount: number;
  onRetry: () => void;
}) {
  const accuracy = answeredCount > 0 ? Math.round((correctCount / answeredCount) * 100) : 0;

  return (
    <Shell>
      <main className="flex flex-1 items-center justify-center p-6">
        <div className="w-full max-w-md rounded-2xl border border-slate-700/60 bg-slate-900/80 p-8 text-center backdrop-blur-sm">
          <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-full bg-emerald-500/10">
            <CheckCircle2 className="h-8 w-8 text-emerald-400" />
          </div>
          <h2 className="text-xl font-bold text-white">Quiz Complete!</h2>
          <p className="mt-1 text-sm text-slate-400">You&apos;ve answered all questions for today.</p>

          <div className="mt-6 grid grid-cols-3 gap-3">
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
              <p className="text-2xl font-bold text-white">{answeredCount}</p>
              <p className="mt-0.5 text-xs text-slate-500">Attempted</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
              <p className="text-2xl font-bold text-emerald-300">{correctCount}</p>
              <p className="mt-0.5 text-xs text-slate-500">Correct</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
              <p className="text-2xl font-bold text-indigo-300">{accuracy}%</p>
              <p className="mt-0.5 text-xs text-slate-500">Accuracy</p>
            </div>
          </div>

          <button
            onClick={onRetry}
            className="mt-6 inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/50 px-5 py-2.5 text-sm font-medium text-slate-300 transition hover:border-indigo-400/50 hover:text-white"
          >
            <RotateCcw className="h-4 w-4" />
            Start New Quiz
          </button>
        </div>
      </main>
    </Shell>
  );
}

// ─── Answer option card ───────────────────────────────────────────────────────
interface OptionCardProps {
  label: string;
  text: string;
  state: 'default' | 'selected' | 'correct' | 'incorrect' | 'reveal-correct';
  disabled: boolean;
  onClick: () => void;
}

function OptionCard({ label, text, state, disabled, onClick }: OptionCardProps) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={cn(
        'group relative flex w-full items-start gap-3 rounded-xl border px-4 py-3.5 text-left transition-all duration-150',
        'focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 focus-visible:ring-offset-1 focus-visible:ring-offset-slate-950',
        state === 'default' &&
          !disabled &&
          'border-slate-700/60 bg-slate-900/50 text-slate-300 hover:border-indigo-400/40 hover:bg-indigo-500/5 hover:text-white',
        state === 'default' &&
          disabled &&
          'border-slate-700/60 bg-slate-900/50 text-slate-400 cursor-default',
        state === 'selected' &&
          'border-indigo-500/60 bg-indigo-500/10 text-indigo-100',
        state === 'correct' &&
          'border-emerald-500/60 bg-emerald-500/10 text-emerald-100',
        state === 'incorrect' &&
          'border-rose-500/50 bg-rose-500/8 text-rose-200',
        state === 'reveal-correct' &&
          'border-emerald-500/40 bg-emerald-500/8 text-emerald-200',
      )}
      aria-label={`Option ${label}: ${text}`}
      aria-pressed={state === 'selected'}
    >
      {/* Letter badge */}
      <span
        className={cn(
          'mt-0.5 flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-md text-xs font-bold transition-colors duration-150',
          state === 'default' && 'bg-slate-800 text-slate-400 group-hover:bg-indigo-500/20 group-hover:text-indigo-300',
          state === 'selected' && 'bg-indigo-500/30 text-indigo-200',
          state === 'correct' && 'bg-emerald-500/30 text-emerald-200',
          state === 'incorrect' && 'bg-rose-500/25 text-rose-300',
          state === 'reveal-correct' && 'bg-emerald-500/20 text-emerald-300',
        )}
      >
        {label}
      </span>
      {/* Answer text */}
      <span className="text-sm leading-relaxed">{text}</span>
      {/* Correct / incorrect icon */}
      {state === 'correct' && (
        <CheckCircle2 className="ml-auto mt-0.5 h-4 w-4 flex-shrink-0 text-emerald-400" />
      )}
      {state === 'incorrect' && (
        <XCircle className="ml-auto mt-0.5 h-4 w-4 flex-shrink-0 text-rose-400" />
      )}
      {state === 'reveal-correct' && (
        <CheckCircle2 className="ml-auto mt-0.5 h-4 w-4 flex-shrink-0 text-emerald-400 opacity-70" />
      )}
    </button>
  );
}

// ─── Feedback banner ──────────────────────────────────────────────────────────
function FeedbackBanner({ result }: { result: AptitudeAnswerResponse }) {
  return (
    <div
      className={cn(
        'rounded-xl border px-4 py-3.5',
        result.correct
          ? 'border-emerald-500/30 bg-emerald-950/30'
          : 'border-rose-500/25 bg-rose-950/20',
      )}
    >
      <div className="flex items-center gap-2">
        {result.correct ? (
          <CheckCircle2 className="h-4 w-4 flex-shrink-0 text-emerald-400" />
        ) : (
          <XCircle className="h-4 w-4 flex-shrink-0 text-rose-400" />
        )}
        <p
          className={cn(
            'text-sm font-semibold',
            result.correct ? 'text-emerald-300' : 'text-rose-300',
          )}
        >
          {result.correct ? 'Correct!' : 'Incorrect'}
        </p>
      </div>

      {!result.correct && (
        <p className="mt-2 text-sm text-slate-300">
          <span className="text-slate-500">Correct answer: </span>
          <span className="font-medium text-slate-200">
            {result.correct_option}. {result.correct_answer}
          </span>
        </p>
      )}

      {result.explanation && (
        <p className="mt-2 text-xs leading-relaxed text-slate-400">{result.explanation}</p>
      )}
    </div>
  );
}

// ─── Main page ────────────────────────────────────────────────────────────────
export default function AptitudePage() {
  const router = useRouter();

  // ── All original state — untouched ────────────────────────────────────────
  const [quiz, setQuiz] = useState<AptitudeQuizResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selected, setSelected] = useState<Record<string, string>>({});
  const [submitted, setSubmitted] = useState(false);
  const [answerResult, setAnswerResult] = useState<AptitudeAnswerResponse | null>(null);
  const [submitting, setSubmitting] = useState(false);

  // ── UI-only additions (do not touch quiz logic) ───────────────────────────
  const [markedForReview, setMarkedForReview] = useState(false);
  const [questionNumber, setQuestionNumber] = useState(1);
  const [correctCount, setCorrectCount] = useState(0);
  const [answeredTotal, setAnsweredTotal] = useState(0);
  // hintKey changes on every new question so HintCard resets its internal state
  const [hintKey, setHintKey] = useState(0);
  // NEW: Track save errors separately from submission errors
  const [saveError, setSaveError] = useState<string | null>(null);

  // ── Auth + load ───────────────────────────────────────────────────────────
  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    getDailyQuiz()
      .then(setQuiz)
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed to load quiz.';
        if (msg.includes('401')) { router.push('/login'); return; }
        setError(msg);
      })
      .finally(() => setLoading(false));
  }, [router]);

  // ── Derived values (same as original) ────────────────────────────────────
  const currentQuestion: AptitudeQuestion | null = quiz?.questions[0] ?? null;
  const selectedAnswer = currentQuestion ? selected[currentQuestion.id] : undefined;
  const hasSelection = Boolean(selectedAnswer);

  // ── Original submit handler — UPDATED to save answer ──────────────────────
  const handleSubmitAnswer = async () => {
    if (!quiz || !currentQuestion || !selected[currentQuestion.id]) return;
    setSubmitting(true);
    setError(null);
    setSaveError(null);
    try {
      // Step 1: Submit answer and validate (backend calculates correctness)
      const result = await submitAptitudeAnswer({
        quiz_id: quiz.quiz_id,
        question_id: currentQuestion.id,
        answer: String.fromCharCode(
          65 + currentQuestion.options.indexOf(selected[currentQuestion.id]),
        ),
      });
      setAnswerResult(result);
      setAnsweredTotal((prev) => prev + 1);
      if (result.correct) setCorrectCount((prev) => prev + 1);

      // Step 2: Save the answer to persistent storage
      // We do this AFTER showing the result, so user sees feedback immediately
      // But we need to get the correct_option for the save call
      const selectedIndex = currentQuestion.options.indexOf(selected[currentQuestion.id]);
      const selectedOption = String.fromCharCode(65 + selectedIndex);
      
      try {
        await saveAptitudeAnswer({
          quiz_id: quiz.quiz_id,
          question_id: currentQuestion.id,
          question: currentQuestion.question,
          category: currentQuestion.category,
          topic: currentQuestion.topic,
          difficulty: currentQuestion.difficulty,
          selected_answer: selectedOption,
          correct_answer: result.correct_answer,
          is_correct: result.correct,
          time_taken_seconds: undefined, // Not tracking time for now
        });
      } catch (saveErr) {
        // Log save errors but don't break the quiz experience
        const msg = saveErr instanceof Error ? saveErr.message : 'Failed to save answer to history.';
        setSaveError(msg);
        console.error('Failed to save answer:', saveErr);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit answer.');
    } finally {
      setSubmitting(false);
    }
  };

  // ── Original next-question handler — UPDATED to clear save error ─────────
  const handleNextQuestion = () => {
    if (!quiz || !answerResult) return;
    if (!answerResult.next_question) {
      setSubmitted(true);
      return;
    }
    setQuiz({ ...quiz, questions: [answerResult.next_question] });
    setSelected({});
    setAnswerResult(null);
    setMarkedForReview(false);
    setSaveError(null); // Clear save error when moving to next question
    setQuestionNumber((n) => n + 1);
    setHintKey((k) => k + 1); // reset HintCard for the new question
  };

  // ── Retry (start fresh session) ───────────────────────────────────────────
  const handleRetry = () => {
    setSubmitted(false);
    setSelected({});
    setAnswerResult(null);
    setMarkedForReview(false);
    setQuestionNumber(1);
    setCorrectCount(0);
    setAnsweredTotal(0);
    setHintKey(0);
    setLoading(true);
    setError(null);
    getDailyQuiz()
      .then(setQuiz)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load quiz.'))
      .finally(() => setLoading(false));
  };

  // ── Determine option display state ────────────────────────────────────────
  function getOptionState(opt: string): OptionCardProps['state'] {
    if (!answerResult) {
      return selectedAnswer === opt ? 'selected' : 'default';
    }
    const correctAnswerText = answerResult.correct_answer;
    const isThisCorrect = opt === correctAnswerText;
    const isThisSelected = selectedAnswer === opt;
    if (isThisSelected && answerResult.correct) return 'correct';
    if (isThisSelected && !answerResult.correct) return 'incorrect';
    if (!isThisSelected && isThisCorrect) return 'reveal-correct';
    return 'default';
  }

  // ─── Render states ────────────────────────────────────────────────────────
  if (loading) return <LoadingScreen />;
  if (error || !quiz) return <ErrorScreen message={error ?? 'Could not load quiz.'} />;
  if (submitted) {
    return (
      <QuizCompleteScreen
        answeredCount={answeredTotal}
        correctCount={correctCount}
        onRetry={handleRetry}
      />
    );
  }

  return (
    <Shell>
      <main className="flex-1 overflow-y-auto px-4 py-6 sm:px-6 lg:px-8">
        <div className="mx-auto w-full max-w-5xl">

          {/* ── Top header bar ─────────────────────────────────────────────── */}
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-500/15">
                <BrainCircuit className="h-4 w-4 text-indigo-400" />
              </div>
              <div>
                <h1 className="text-base font-bold leading-tight text-white">Daily Aptitude</h1>
                <p className="text-xs text-slate-500">Test your placement readiness</p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              {/* Mark for review pill */}
              <button
                onClick={() => setMarkedForReview((v) => !v)}
                className={cn(
                  'flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition',
                  markedForReview
                    ? 'border-amber-400/50 bg-amber-400/10 text-amber-300'
                    : 'border-slate-700 bg-transparent text-slate-400 hover:border-slate-600 hover:text-slate-300',
                )}
                aria-pressed={markedForReview}
                aria-label="Mark this question for review"
              >
                <Flag className="h-3 w-3" />
                {markedForReview ? 'Marked' : 'Mark for Review'}
              </button>

              {/* Question counter */}
              <span className="rounded-full border border-slate-700/60 bg-slate-900/60 px-3 py-1 text-xs font-medium text-slate-400">
                Question {questionNumber}
              </span>
            </div>
          </div>

          {/* ── Progress bar ────────────────────────────────────────────────── */}
          <div className="mb-6">
            <div className="h-1 w-full overflow-hidden rounded-full bg-slate-800">
              <div
                className="h-full rounded-full bg-indigo-500 transition-all duration-500"
                style={{
                  width: answerResult ? '100%' : '0%',
                  backgroundColor: answerResult?.correct ? '#34d399' : undefined,
                }}
              />
            </div>
          </div>

          {/* ── Main two-column layout ───────────────────────────────────────── */}
          <div className="grid gap-5 lg:grid-cols-[1fr_280px]">

            {/* ── LEFT: Question card ─────────────────────────────────────────── */}
            <div className="space-y-4">
              {currentQuestion && (
                <div className="rounded-2xl border border-slate-700/60 bg-slate-900/60 backdrop-blur-sm">

                  {/* Card header */}
                  <div className="flex flex-wrap items-center gap-2 border-b border-slate-800/70 px-5 py-3.5">
                    <span className="rounded-md border border-indigo-500/25 bg-indigo-500/10 px-2 py-0.5 text-[11px] font-semibold uppercase tracking-widest text-indigo-300">
                      {currentQuestion.category || 'Aptitude'}
                    </span>
                    {currentQuestion.topic && (
                      <span className="text-xs text-slate-500">{currentQuestion.topic}</span>
                    )}
                    {currentQuestion.difficulty && (
                      <span
                        className={cn(
                          'rounded-md border px-2 py-0.5 text-[11px] font-medium capitalize',
                          difficultyClass(currentQuestion.difficulty),
                        )}
                      >
                        {currentQuestion.difficulty}
                      </span>
                    )}
                    <span className="ml-auto text-xs text-slate-600">#{currentQuestion.id.slice(-6)}</span>
                  </div>

                  {/* Question body */}
                  <div className="px-5 py-5">
                    <p className="text-base font-medium leading-relaxed text-slate-100">
                      {currentQuestion.question}
                    </p>
                  </div>

                  {/* Answer options */}
                  <div className="space-y-2.5 px-5 pb-5">
                    {currentQuestion.options.map((opt, idx) => (
                      <OptionCard
                        key={opt}
                        label={OPTION_LABELS[idx] ?? String(idx + 1)}
                        text={opt}
                        state={getOptionState(opt)}
                        disabled={answerResult !== null}
                        onClick={() =>
                          setSelected((prev) => ({ ...prev, [currentQuestion.id]: opt }))
                        }
                      />
                    ))}
                  </div>

                  {/* AI Hint — hidden after answer is submitted */}
                  {!answerResult && (
                    <HintCard
                      key={hintKey}
                      question={currentQuestion.question}
                      options={currentQuestion.options}
                      category={currentQuestion.category}
                      difficulty={currentQuestion.difficulty}
                      selectedAnswer={selectedAnswer ?? null}
                      onFetch={getAptitudeHint}
                      disabled={false}
                    />
                  )}

                  {/* Feedback banner */}
                  {answerResult && (
                    <div className="px-5 pb-4">
                      <FeedbackBanner result={answerResult} />
                    </div>
                  )}

                  {/* Save error banner */}
                  {saveError && (
                    <div className="mx-5 mb-4 rounded-xl border border-amber-500/30 bg-amber-950/30 px-4 py-3">
                      <div className="flex items-center gap-2">
                        <AlertCircle className="h-4 w-4 flex-shrink-0 text-amber-400" />
                        <p className="text-sm text-amber-300">
                          Answer submitted, but failed to save to history: {saveError}
                        </p>
                      </div>
                    </div>
                  )}

                  {/* Action footer */}
                  <div className="flex items-center justify-between border-t border-slate-800/70 px-5 py-3.5">
                    {/* Error */}
                    {error && (
                      <p className="text-xs text-rose-400">{error}</p>
                    )}
                    {!error && <span />}

                    {/* Primary action */}
                    <button
                      onClick={answerResult ? handleNextQuestion : handleSubmitAnswer}
                      disabled={submitting || (!answerResult && !hasSelection)}
                      className={cn(
                        'flex items-center gap-2 rounded-xl px-5 py-2.5 text-sm font-semibold transition-all duration-150',
                        'focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 focus-visible:ring-offset-1 focus-visible:ring-offset-slate-950',
                        answerResult
                          ? answerResult.next_question
                            ? 'bg-indigo-600 text-white hover:bg-indigo-500 active:scale-95'
                            : 'bg-emerald-600 text-white hover:bg-emerald-500 active:scale-95'
                          : hasSelection
                          ? 'bg-indigo-600 text-white hover:bg-indigo-500 active:scale-95'
                          : 'cursor-not-allowed bg-slate-800 text-slate-500',
                      )}
                      aria-label={
                        submitting
                          ? 'Submitting…'
                          : answerResult
                          ? answerResult.next_question
                            ? 'Next question'
                            : 'Finish quiz'
                          : 'Submit answer'
                      }
                    >
                      {submitting ? (
                        <>
                          <Loader2 className="h-4 w-4 animate-spin" />
                          Submitting…
                        </>
                      ) : answerResult ? (
                        answerResult.next_question ? (
                          <>
                            Next Question
                            <ChevronRight className="h-4 w-4" />
                          </>
                        ) : (
                          <>
                            <CheckCircle2 className="h-4 w-4" />
                            Finish Quiz
                          </>
                        )
                      ) : (
                        <>
                          <CheckCircle2 className="h-4 w-4" />
                          Submit Answer
                        </>
                      )}
                    </button>
                  </div>
                </div>
              )}
            </div>

            {/* ── RIGHT: Quiz overview sidebar ────────────────────────────────── */}
            <aside className="space-y-4">

              {/* Stats card */}
              <div className="rounded-2xl border border-slate-700/60 bg-slate-900/60 p-4 backdrop-blur-sm">
                <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Session Overview
                </h2>
                <div className="space-y-2.5">
                  <OverviewRow label="Answered" value={String(answeredTotal)} color="text-white" />
                  <OverviewRow
                    label="Correct"
                    value={String(correctCount)}
                    color="text-emerald-300"
                  />
                  <OverviewRow
                    label="Incorrect"
                    value={String(answeredTotal - correctCount)}
                    color="text-rose-300"
                  />
                  {answeredTotal > 0 && (
                    <OverviewRow
                      label="Accuracy"
                      value={`${Math.round((correctCount / answeredTotal) * 100)}%`}
                      color="text-indigo-300"
                    />
                  )}
                  {markedForReview && (
                    <OverviewRow label="Flagged" value="1" color="text-amber-300" />
                  )}
                </div>
              </div>

              {/* Current question info */}
              {currentQuestion && (
                <div className="rounded-2xl border border-slate-700/60 bg-slate-900/60 p-4 backdrop-blur-sm">
                  <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Question Info
                  </h2>
                  <div className="space-y-2.5">
                    <OverviewRow
                      label="Category"
                      value={currentQuestion.category || '—'}
                      color="text-slate-300"
                    />
                    {currentQuestion.topic && (
                      <OverviewRow label="Topic" value={currentQuestion.topic} color="text-slate-300" />
                    )}
                    {currentQuestion.difficulty && (
                      <OverviewRow
                        label="Difficulty"
                        value={
                          currentQuestion.difficulty.charAt(0).toUpperCase() +
                          currentQuestion.difficulty.slice(1)
                        }
                        color={
                          currentQuestion.difficulty.toLowerCase() === 'easy'
                            ? 'text-emerald-300'
                            : currentQuestion.difficulty.toLowerCase() === 'hard'
                            ? 'text-rose-300'
                            : 'text-amber-300'
                        }
                      />
                    )}
                  </div>
                </div>
              )}

              {/* Quiz ID reference */}
              <p className="px-1 text-[11px] text-slate-700">
                Session: {quiz.quiz_id.slice(-8)}
              </p>
            </aside>
          </div>
        </div>
      </main>
    </Shell>
  );
}

// ─── Small helper component ───────────────────────────────────────────────────
function OverviewRow({
  label,
  value,
  color,
}: {
  label: string;
  value: string;
  color: string;
}) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-xs text-slate-500">{label}</span>
      <span className={cn('text-sm font-semibold', color)}>{value}</span>
    </div>
  );
}
