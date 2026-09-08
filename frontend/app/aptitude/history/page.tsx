'use client';

import React, { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import {
  AlertCircle,
  ArrowLeft,
  BrainCircuit,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Filter,
  Loader2,
  XCircle,
} from 'lucide-react';
import {
  getAptitudeHistory,
  getAptitudeStats,
  AptitudeHistoryResponse,
  AptitudeStatsResponse,
} from '@/services/aptitude';
import { isAuthenticated } from '@/services/auth';
import { cn } from '@/lib/utils';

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

function LoadingScreen() {
  return (
    <Shell>
      <main className="flex flex-1 items-center justify-center">
        <div className="flex flex-col items-center gap-3 text-slate-400">
          <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
          <p className="text-sm">Loading your aptitude history…</p>
        </div>
      </main>
    </Shell>
  );
}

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

interface StatsCardProps {
  label: string;
  value: string | number;
  icon?: React.ReactNode;
  color?: string;
}

function StatsCard({ label, value, icon, color = 'text-indigo-400' }: StatsCardProps) {
  return (
    <div className="rounded-xl border border-slate-700/60 bg-slate-900/60 p-4 backdrop-blur-sm">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs font-medium text-slate-500">{label}</p>
          <p className={cn('mt-1 text-2xl font-bold', color)}>{value}</p>
        </div>
        {icon && <div className="text-slate-600">{icon}</div>}
      </div>
    </div>
  );
}

interface QuestionCardProps {
  id: string;
  question: string;
  category: string;
  topic?: string;
  difficulty?: string;
  selectedAnswer: string;
  correctAnswer: string;
  isCorrect: boolean;
  answeredAt?: string;
}

function QuestionCard({
  id,
  question,
  category,
  topic,
  difficulty,
  selectedAnswer,
  correctAnswer,
  isCorrect,
  answeredAt,
}: QuestionCardProps) {
  const displayDate = answeredAt
    ? new Date(answeredAt).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      })
    : 'Unknown';

  return (
    <div className="rounded-xl border border-slate-700/60 bg-slate-900/60 p-4 backdrop-blur-sm">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 space-y-2">
          {/* Result badge and question */}
          <div className="flex items-start gap-2">
            {isCorrect ? (
              <CheckCircle2 className="mt-0.5 h-5 w-5 flex-shrink-0 text-emerald-400" />
            ) : (
              <XCircle className="mt-0.5 h-5 w-5 flex-shrink-0 text-rose-400" />
            )}
            <p className="text-sm font-medium leading-relaxed text-slate-100">{question}</p>
          </div>

          {/* Category, topic, difficulty */}
          <div className="flex flex-wrap items-center gap-2 pl-7">
            <span className="text-xs text-slate-500">{category}</span>
            {topic && <span className="text-xs text-slate-600">•</span>}
            {topic && <span className="text-xs text-slate-500">{topic}</span>}
            {difficulty && <span className="text-xs text-slate-600">•</span>}
            {difficulty && (
              <span
                className={cn(
                  'text-xs capitalize',
                  difficulty.toLowerCase() === 'easy'
                    ? 'text-emerald-400'
                    : difficulty.toLowerCase() === 'hard'
                    ? 'text-rose-400'
                    : 'text-amber-400',
                )}
              >
                {difficulty}
              </span>
            )}
          </div>

          {/* Answers */}
          <div className="pl-7 space-y-1">
            <p className="text-xs">
              <span className="text-slate-500">Your answer: </span>
              <span className="font-medium text-slate-300">{selectedAnswer}</span>
            </p>
            {!isCorrect && (
              <p className="text-xs">
                <span className="text-slate-500">Correct answer: </span>
                <span className="font-medium text-emerald-300">{correctAnswer}</span>
              </p>
            )}
          </div>
        </div>

        {/* Date and result badge */}
        <div className="flex flex-col items-end gap-2">
          <span className="text-xs text-slate-500">{displayDate}</span>
          <span
            className={cn(
              'rounded-full px-2.5 py-0.5 text-xs font-semibold',
              isCorrect
                ? 'bg-emerald-500/10 text-emerald-300'
                : 'bg-rose-500/10 text-rose-300',
            )}
          >
            {isCorrect ? 'Correct' : 'Incorrect'}
          </span>
        </div>
      </div>
    </div>
  );
}

export default function AptitudeHistoryPage() {
  return (
    <React.Suspense fallback={<LoadingScreen />}>
      <AptitudeHistoryContent />
    </React.Suspense>
  );
}

function AptitudeHistoryContent() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [history, setHistory] = useState<AptitudeHistoryResponse | null>(null);
  const [stats, setStats] = useState<AptitudeStatsResponse | null>(null);

  // Filter state
  const [category, setCategory] = useState<string>('');
  const [resultFilter, setResultFilter] = useState<'all' | 'correct' | 'incorrect'>('all');

  // Auth + load
  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    const fetchData = async () => {
      try {
        const page = parseInt(searchParams.get('page') || '1', 10);
        const pageSize = 20;

        // Fetch history
        const historyRes = await getAptitudeHistory(
          page,
          pageSize,
          category || undefined,
          resultFilter === 'all' ? undefined : resultFilter === 'correct',
        );
        setHistory(historyRes);

        // Fetch stats
        const statsRes = await getAptitudeStats();
        setStats(statsRes);
      } catch (err) {
        const msg = err instanceof Error ? err.message : 'Failed to load history.';
        if (msg.includes('401')) {
          router.push('/login');
          return;
        }
        setError(msg);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [router, searchParams, category, resultFilter]);

  // Derived category list from stats
  const categories = stats
    ? Object.keys(stats.by_category).sort()
    : [];

  // Pagination helpers
  const currentPage = history?.page || 1;
  const totalPages = history ? Math.ceil(history.total / history.page_size) : 0;

  const handlePreviousPage = () => {
    if (currentPage > 1) {
      router.push(`/aptitude/history?page=${currentPage - 1}`);
    }
  };

  const handleNextPage = () => {
    if (currentPage < totalPages) {
      router.push(`/aptitude/history?page=${currentPage + 1}`);
    }
  };

  if (loading) return <LoadingScreen />;
  if (error) return <ErrorScreen message={error} />;

  return (
    <Shell>
      <main className="flex-1 overflow-y-auto px-4 py-6 sm:px-6 lg:px-8">
        <div className="mx-auto w-full max-w-6xl space-y-6">

          {/* Header */}
          <div className="flex items-center gap-3 mb-2">
            <button
              onClick={() => router.push('/aptitude')}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-700/50 bg-slate-900/50 px-3 py-2 text-xs font-medium text-slate-400 transition hover:border-slate-600 hover:text-slate-300"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Back
            </button>
            <div>
              <h1 className="text-2xl font-bold text-white">Aptitude History</h1>
              <p className="text-sm text-slate-400">Review your past answers and progress</p>
            </div>
          </div>

          {/* Stats cards */}
          {stats && (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-6">
              <StatsCard
                label="Total Questions"
                value={stats.total_attempted}
                color="text-white"
              />
              <StatsCard
                label="Correct"
                value={stats.correct}
                color="text-emerald-300"
              />
              <StatsCard
                label="Incorrect"
                value={stats.incorrect}
                color="text-rose-300"
              />
              <StatsCard
                label="Accuracy"
                value={`${stats.accuracy}%`}
                color="text-indigo-300"
              />
              <StatsCard
                label="Current Streak"
                value={stats.current_streak}
                color="text-amber-300"
              />
              <StatsCard
                label="Best Streak"
                value={stats.best_streak}
                color="text-cyan-300"
              />
            </div>
          )}

          {/* Category performance */}
          {stats && Object.keys(stats.by_category).length > 0 && (
            <div className="rounded-xl border border-slate-700/60 bg-slate-900/60 p-5 backdrop-blur-sm">
              <h2 className="mb-4 text-sm font-semibold text-white">Performance by Category</h2>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {Object.entries(stats.by_category).map(([catName, catStats]) => (
                  <div
                    key={catName}
                    className="rounded-lg border border-slate-800/50 bg-slate-950/40 p-3"
                  >
                    <p className="text-xs font-medium text-slate-400">{catName}</p>
                    <div className="mt-2 flex items-end justify-between">
                      <div>
                        <p className="text-lg font-bold text-white">{catStats.accuracy}%</p>
                        <p className="text-xs text-slate-500">
                          {catStats.correct}/{catStats.attempted}
                        </p>
                      </div>
                      <div
                        className="h-12 w-full rounded-lg bg-gradient-to-r from-indigo-600/30 to-indigo-600/10"
                        style={{
                          backgroundImage: `linear-gradient(90deg, rgb(99, 102, 241) 0%, rgb(99, 102, 241) ${catStats.accuracy}%, rgb(15, 23, 42) ${catStats.accuracy}%, rgb(15, 23, 42) 100%)`,
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Filters */}
          <div className="rounded-xl border border-slate-700/60 bg-slate-900/60 p-4 backdrop-blur-sm">
            <div className="flex flex-wrap items-center gap-3">
              <div className="flex items-center gap-2 text-slate-400">
                <Filter className="h-4 w-4" />
                <span className="text-xs font-medium uppercase tracking-wider">Filter</span>
              </div>

              {/* Category filter */}
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-slate-600"
              >
                <option value="">All Categories</option>
                {categories.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>

              {/* Result filter */}
              <select
                value={resultFilter}
                onChange={(e) => setResultFilter(e.target.value as 'all' | 'correct' | 'incorrect')}
                className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-slate-600"
              >
                <option value="all">All Results</option>
                <option value="correct">Correct Only</option>
                <option value="incorrect">Incorrect Only</option>
              </select>
            </div>
          </div>

          {/* History items */}
          <div className="space-y-3">
            {history && history.items.length > 0 ? (
              history.items.map((item) => (
                <QuestionCard
                  key={item.id}
                  id={item.id}
                  question={item.question || 'Question'}
                  category={item.category || 'Unknown'}
                  topic={item.topic || undefined}
                  difficulty={item.difficulty || undefined}
                  selectedAnswer={item.selected_answer}
                  correctAnswer={item.correct_answer}
                  isCorrect={item.is_correct}
                  answeredAt={item.answered_at || undefined}
                />
              ))
            ) : (
              <div className="rounded-xl border border-slate-700/60 bg-slate-900/60 p-8 text-center backdrop-blur-sm">
                <p className="text-sm text-slate-400">No answers yet. Start practicing!</p>
              </div>
            )}
          </div>

          {/* Pagination */}
          {history && history.total > 0 && (
            <div className="flex items-center justify-between">
              <p className="text-xs text-slate-500">
                Showing {(currentPage - 1) * history.page_size + 1} to{' '}
                {Math.min(currentPage * history.page_size, history.total)} of {history.total}
              </p>

              <div className="flex items-center gap-2">
                <button
                  onClick={handlePreviousPage}
                  disabled={currentPage === 1}
                  className="rounded-lg border border-slate-700/50 bg-slate-900/50 p-1.5 text-slate-400 transition disabled:opacity-50 disabled:cursor-not-allowed hover:border-slate-600 hover:text-slate-300"
                >
                  <ChevronLeft className="h-4 w-4" />
                </button>

                <span className="text-xs font-medium text-slate-400">
                  Page {currentPage} of {totalPages}
                </span>

                <button
                  onClick={handleNextPage}
                  disabled={currentPage === totalPages}
                  className="rounded-lg border border-slate-700/50 bg-slate-900/50 p-1.5 text-slate-400 transition disabled:opacity-50 disabled:cursor-not-allowed hover:border-slate-600 hover:text-slate-300"
                >
                  <ChevronRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          )}

        </div>
      </main>
    </Shell>
  );
}
