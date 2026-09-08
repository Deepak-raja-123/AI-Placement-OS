'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { CheckCircle2, Loader2, Trophy, XCircle } from 'lucide-react';
import { Navbar } from '@/components/layout/Navbar';
import { Sidebar } from '@/components/layout/Sidebar';
import { getConnectionsHistory, ConnectionsHistoryItem } from '@/services/games';
import { cn } from '@/lib/utils';
import { formatDate, formatTime } from '@/components/connections/types';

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

export default function ConnectionsHistoryPage() {
  const [items, setItems] = useState<ConnectionsHistoryItem[] | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getConnectionsHistory()
      .then(setItems)
      .catch(() => setError('Unable to load Connections history.'));
  }, []);

  return (
    <Shell>
      <main className="mx-auto w-full max-w-5xl space-y-6 p-5 sm:p-8">
        {/* Breadcrumb */}
        <div className="flex items-center gap-2 text-sm text-slate-400">
          <Link href="/games" className="hover:text-slate-200 transition">Games</Link>
          <span>/</span>
          <Link href="/games/connections" className="hover:text-slate-200 transition">Connection Challenge</Link>
          <span>/</span>
          <span className="text-slate-200">History</span>
        </div>

        <header>
          <p className="text-xs uppercase tracking-[0.24em] text-indigo-400">Puzzle Record</p>
          <h1 className="mt-2 text-3xl font-bold text-white">Connection Challenge History</h1>
          <p className="mt-1 text-sm text-slate-400">Your record of professional matching challenges.</p>
        </header>

        {items === null && !error ? (
          <div className="flex justify-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
          </div>
        ) : error ? (
          <p className="rounded-xl border border-rose-400/30 bg-rose-950/20 p-4 text-sm text-rose-300">{error}</p>
        ) : items?.length ? (
          <>
            {/* Summary stats */}
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              <StatCard label="Played" value={items.length} />
              <StatCard
                label="Won"
                value={items.filter((i) => i.won).length}
                color="text-emerald-300"
              />
              <StatCard
                label="Perfect"
                value={items.filter((i) => i.is_perfect).length}
                color="text-amber-300"
              />
              <StatCard
                label="Total XP"
                value={`+${items.reduce((acc, i) => acc + i.xp_earned, 0)}`}
                color="text-amber-300"
              />
            </div>

            {/* Table */}
            <div className="overflow-x-auto rounded-2xl border border-slate-800">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-900/80 text-slate-400">
                  <tr>
                    <th className="px-4 py-3">Date</th>
                    <th className="px-4 py-3">Puzzle</th>
                    <th className="px-4 py-3">Score</th>
                    <th className="px-4 py-3">Mistakes</th>
                    <th className="px-4 py-3">Time</th>
                    <th className="px-4 py-3">XP</th>
                    <th className="px-4 py-3">Result</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800 text-slate-200">
                  {items.map((item) => (
                    <tr key={item.id} className="hover:bg-slate-800/30 transition">
                      <td className="px-4 py-3 text-slate-400">{formatDate(item.challenge_date)}</td>
                      <td className="px-4 py-3 font-mono text-indigo-400">
                        #{item.challenge_id.replace('connection-challenge-', '')}
                      </td>
                      <td className="px-4 py-3 font-semibold text-cyan-300">{item.score}</td>
                      <td className="px-4 py-3">
                        <span className={item.mistakes === 0 ? 'text-emerald-400 font-semibold' : 'text-amber-400'}>
                          {item.mistakes} / 4
                        </span>
                      </td>
                      <td className="px-4 py-3 font-mono">{formatTime(item.duration_seconds)}</td>
                      <td className="px-4 py-3 text-amber-300 font-semibold">+{item.xp_earned}</td>
                      <td className="px-4 py-3">
                        {item.is_perfect ? (
                          <span className="inline-flex items-center gap-1 rounded-full bg-amber-400/15 px-2.5 py-1 text-xs font-semibold text-amber-300">
                            ✨ Perfect
                          </span>
                        ) : item.won ? (
                          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-400/15 px-2.5 py-1 text-xs font-semibold text-emerald-300">
                            <CheckCircle2 className="h-3 w-3" /> Won
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 rounded-full bg-rose-400/15 px-2.5 py-1 text-xs font-semibold text-rose-300">
                            <XCircle className="h-3 w-3" /> Lost
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        ) : (
          <div className="rounded-xl border border-dashed border-slate-800 p-10 text-center">
            <Trophy className="mx-auto mb-3 h-10 w-10 text-slate-700" />
            <p className="text-sm text-slate-500">No Connections history yet.</p>
            <Link
              href="/games/connections"
              className="mt-4 inline-block rounded-xl bg-indigo-600/30 border border-indigo-400/30 px-4 py-2 text-sm font-semibold text-indigo-300 hover:bg-indigo-600/50 transition"
            >
              Play today&apos;s puzzle →
            </Link>
          </div>
        )}
      </main>
    </Shell>
  );
}

function StatCard({ label, value, color = 'text-white' }: { label: string; value: string | number; color?: string }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <p className="text-xs text-slate-500">{label}</p>
      <p className={cn('mt-1 text-2xl font-bold', color)}>{value}</p>
    </div>
  );
}
