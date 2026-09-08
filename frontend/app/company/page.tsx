'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { Building2, Search, Loader2, AlertCircle, CheckCircle } from 'lucide-react';
import { getCompanyDetails, CompanyResponse } from '@/services/company';
import { isAuthenticated } from '@/services/auth';

const POPULAR_COMPANIES = ['zoho', 'tcs', 'infosys', 'wipro', 'google', 'amazon'];

export default function CompanyPage() {
  const router = useRouter();
  const [slug, setSlug] = useState('');
  const [data, setData] = useState<CompanyResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async (companySlug: string) => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    const s = companySlug.trim().toLowerCase();
    if (!s) return;
    setSlug(s); setLoading(true); setError(null); setData(null);
    try {
      const res = await getCompanyDetails(s);
      setData(res);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to load company data.';
      if (msg.includes('401')) { router.push('/login'); return; }
      setError(msg);
    } finally { setLoading(false); }
  };

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="p-6 space-y-6 max-w-3xl mx-auto w-full">
          <div>
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <Building2 className="w-6 h-6 text-purple-400" />
              Company Preparation
            </h2>
            <p className="text-sm text-slate-400 mt-1">Search any company to get prep strategy and readiness breakdown.</p>
          </div>

          {/* Search */}
          <div className="flex gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
              <input
                type="text"
                value={slug}
                onChange={(e) => setSlug(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSearch(slug)}
                placeholder="Enter company name (e.g. zoho, tcs)"
                className="w-full bg-slate-900 border border-slate-800 rounded-xl pl-10 pr-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
              />
            </div>
            <button
              onClick={() => handleSearch(slug)}
              disabled={loading || !slug.trim()}
              className="gradient-button px-5 py-2.5 rounded-xl text-white text-sm font-semibold disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Search'}
            </button>
          </div>

          {/* Quick select */}
          <div className="flex flex-wrap gap-2">
            {POPULAR_COMPANIES.map((c) => (
              <button key={c} onClick={() => handleSearch(c)}
                className="text-xs px-3 py-1.5 rounded-full glass-card border border-slate-700 text-slate-300 hover:border-indigo-500/40 capitalize transition">
                {c}
              </button>
            ))}
          </div>

          {error && (
            <div className="flex items-start gap-2 px-4 py-3 rounded-xl border border-red-500/30 bg-red-500/10 text-sm text-red-400">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />{error}
            </div>
          )}

          {data && (
            <div className="space-y-5">
              {/* Company Info */}
              <div className="glass-card p-6 rounded-2xl border border-purple-500/20 bg-purple-950/10 space-y-4">
                <div>
                  <h3 className="text-lg font-bold text-white">{data.company.name}</h3>
                  <p className="text-xs text-slate-400 mt-1">{data.company.eligibility}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Selection Rounds</p>
                  <div className="flex flex-wrap gap-2">
                    {data.company.rounds.map((r, i) => (
                      <span key={i} className="text-xs px-3 py-1 rounded-full bg-slate-800 border border-slate-700 text-slate-300">
                        {i + 1}. {r}
                      </span>
                    ))}
                  </div>
                </div>
                <div>
                  <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Key Topics</p>
                  <div className="flex flex-wrap gap-2">
                    {data.company.important_topics.map((t) => (
                      <span key={t} className="text-xs px-2.5 py-1 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-300">{t}</span>
                    ))}
                  </div>
                </div>
              </div>

              {/* Readiness */}
              {Object.keys(data.user_company_readiness).length > 0 && (
                <div className="glass-card p-6 rounded-2xl border border-slate-800">
                  <h4 className="text-sm font-bold text-slate-200 mb-4 uppercase tracking-wider">Your Readiness</h4>
                  <div className="space-y-3">
                    {Object.entries(data.user_company_readiness).map(([k, v]) => (
                      <div key={k}>
                        <div className="flex justify-between text-xs mb-1">
                          <span className="text-slate-400 capitalize">{k}</span>
                          <span className="font-bold text-slate-200">{v}%</span>
                        </div>
                        <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                          <div className="h-full bg-indigo-500 rounded-full" style={{ width: `${v}%` }} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* AI Plan */}
              {data.ai_improvement_plan.length > 0 && (
                <div className="glass-card p-6 rounded-2xl border border-emerald-500/20 bg-emerald-950/10">
                  <h4 className="text-sm font-bold text-emerald-300 mb-3 flex items-center gap-2">
                    <CheckCircle className="w-4 h-4" /> AI Improvement Plan
                  </h4>
                  <ul className="space-y-2">
                    {data.ai_improvement_plan.map((item, i) => (
                      <li key={i} className="text-xs text-slate-300 flex gap-2">
                        <span className="text-emerald-400 shrink-0">→</span>{item}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
