'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { AlertCircle, BarChart3, BriefcaseBusiness, Loader2, MapPin, Radio, WalletCards } from 'lucide-react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { getJobMarketAnalytics, JobMarketAnalytics, JobMarketBucket } from '@/services/analytics';
import { isAuthenticated } from '@/services/auth';

function Ranking({ title, items }: { title: string; items: JobMarketBucket[] }) {
  const visible = items.slice(0, 8);
  const maximum = Math.max(...visible.map((item) => item.count), 1);
  return (
    <section className="glass-card rounded-2xl border border-slate-800 p-5">
      <h2 className="mb-4 text-sm font-bold uppercase tracking-wider text-slate-200">{title}</h2>
      {visible.length === 0 ? <p className="text-sm text-slate-500">Unavailable from saved job data.</p> : (
        <div className="space-y-3">
          {visible.map((item) => (
            <div key={item.label}>
              <div className="mb-1 flex justify-between gap-3 text-xs"><span className="truncate text-slate-400">{item.label}</span><span className="font-semibold text-slate-200">{item.count}</span></div>
              <div className="h-2 overflow-hidden rounded-full bg-slate-800"><div className="h-full rounded-full bg-cyan-400" style={{ width: `${(item.count / maximum) * 100}%` }} /></div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

export default function JobMarketPage() {
  const router = useRouter();
  const [data, setData] = useState<JobMarketAnalytics | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    getJobMarketAnalytics().then(setData).catch((err) => setError(err instanceof Error ? err.message : 'Failed to load job market analytics.'));
  }, [router]);

  return <div className="flex min-h-screen bg-slate-950"><Sidebar /><div className="flex min-w-0 flex-1 flex-col"><Navbar /><main className="space-y-6 overflow-y-auto p-6">
    <header><h1 className="flex items-center gap-2 text-2xl font-bold text-white"><BarChart3 className="h-7 w-7 text-cyan-400" />Job Market</h1><p className="mt-1 text-sm text-slate-400">Analytics from your saved Adzuna job listings.</p></header>
    {!data && !error && <div className="flex items-center gap-3 text-slate-400"><Loader2 className="h-5 w-5 animate-spin" />Loading market data...</div>}
    {error && <div className="flex items-center gap-3 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-red-300"><AlertCircle className="h-5 w-5" />{error}</div>}
    {data && <>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          { label: 'Saved jobs analyzed', value: data.total_jobs, icon: BriefcaseBusiness },
          { label: 'Cities represented', value: data.jobs_by_city.length, icon: MapPin },
          { label: 'Remote listings', value: data.remote_available ? data.remote_jobs : 'Unavailable', icon: Radio },
          { label: 'Average salary', value: data.salary.available && data.salary.average ? `₹${data.salary.average.toLocaleString('en-IN')}` : 'Unavailable', icon: WalletCards },
        ].map(({ label, value, icon: Icon }) => <div key={label} className="glass-card rounded-2xl border border-slate-800 p-5"><Icon className="mb-4 h-5 w-5 text-cyan-400" /><p className="text-xs uppercase tracking-wider text-slate-500">{label}</p><p className="mt-1 text-2xl font-bold text-white">{value}</p></div>)}
      </div>
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2"><Ranking title="Top hiring cities" items={data.jobs_by_city} /><Ranking title="Popular job roles" items={data.jobs_by_role} /><Ranking title="Most in-demand skills" items={data.jobs_by_skill} /><Ranking title="Employment type" items={data.jobs_by_employment_type} /></div>
      <section className="glass-card rounded-2xl border border-slate-800 p-5"><h2 className="mb-3 text-sm font-bold uppercase tracking-wider text-slate-200">Salary insights</h2><p className="text-sm text-slate-400">{data.salary.available ? `Observed range: ₹${data.salary.min?.toLocaleString('en-IN')} to ₹${data.salary.max?.toLocaleString('en-IN')} (${data.salary.currency ?? 'currency unavailable'}).` : 'Salary data is unavailable in the saved listings.'}</p></section>
    </>}
  </main></div></div>;
}
