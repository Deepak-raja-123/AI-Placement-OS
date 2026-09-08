'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import {
  Briefcase, MapPin, Loader2, AlertCircle, Bookmark, ArrowUpRight, Trash2
} from 'lucide-react';
import { getSavedJobs, unsaveJob, Job } from '@/services/jobs';
import { isAuthenticated } from '@/services/auth';
import { formatJobLabel, formatJobSalary } from '@/utils/jobFormatters';

function SavedJobsPageContent() {
  const router = useRouter();
  
  // State
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deletingJobId, setDeletingJobId] = useState<string | null>(null);

  // Check authentication
  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }
    loadSavedJobs();
  }, [router]);

  const loadSavedJobs = async () => {
    setLoading(true);
    setError(null);
    try {
      const saved = await getSavedJobs();
      setJobs(saved);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to load saved jobs.';
      if (msg.includes('401')) {
        router.push('/login');
        return;
      }
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleUnsave = async (jobId: string) => {
    setDeletingJobId(jobId);
    try {
      await unsaveJob(jobId);
      setJobs((current) => current.filter((job) => job.id !== jobId));
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to remove saved job.';
      setError(msg);
    } finally {
      setDeletingJobId(null);
    }
  };

  const openDetails = (job: Job) => {
    sessionStorage.setItem(`job:${job.id}`, JSON.stringify(job));
    router.push(`/jobs/${encodeURIComponent(job.id)}`);
  };

  const formatDate = (dateString?: string) => {
    if (!dateString) return '';
    try {
      const date = new Date(dateString);
      return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      });
    } catch {
      return dateString;
    }
  };

  return (
    <>
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white flex items-center gap-2">
          <Bookmark className="w-8 h-8 text-amber-400 fill-current" />
          Saved Jobs
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Jobs you've bookmarked for later.
        </p>
      </div>

      {/* Error State */}
      {error && (
        <div className="flex gap-3 p-4 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400">
          <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-medium">Error</p>
            <p className="text-sm text-red-300/80">{error}</p>
          </div>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="flex flex-col items-center justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-indigo-500 mb-3" />
          <span className="text-slate-400">Loading saved jobs...</span>
        </div>
      )}

      {/* Empty State */}
      {!loading && jobs.length === 0 && !error && (
        <div className="flex flex-col items-center justify-center py-12 text-center">
          <Bookmark className="w-12 h-12 text-slate-600 mb-4 opacity-50" />
          <p className="text-lg font-medium text-slate-300">No saved jobs yet</p>
          <p className="text-sm text-slate-400 mt-1 max-w-md">
            Save jobs you're interested in and they'll appear here. You can easily access them anytime.
          </p>
          <button
            onClick={() => router.push('/jobs')}
            className="mt-4 px-4 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white rounded-lg font-medium transition"
          >
            Find Jobs
          </button>
        </div>
      )}

      {/* Results Info */}
      {!loading && jobs.length > 0 && (
        <div className="flex items-center justify-between border-b border-slate-800/70 pb-3">
          <span className="text-sm font-medium text-slate-300">{jobs.length} saved job{jobs.length !== 1 ? 's' : ''}</span>
        </div>
      )}

      {/* Job Cards */}
      {!loading && jobs.length > 0 && (
        <div className="space-y-4">
          {jobs.map((job) => (
            <div
              key={job.id}
              className="glass-panel border border-slate-800/80 hover:border-indigo-500/30 p-4 sm:p-5 rounded-xl transition-all hover:shadow-lg hover:shadow-indigo-500/10"
            >
              <div className="grid gap-4 lg:grid-cols-[1fr_220px] lg:gap-8">
                {/* Job Info */}
                <div className="flex-1">
                  <div className="flex items-start gap-3 mb-2">
                    <Briefcase className="w-5 h-5 text-indigo-400 flex-shrink-0 mt-0.5" />
                    <div>
                      <h3 className="text-base sm:text-lg font-semibold text-white leading-snug">
                        {job.title}
                      </h3>
                      <p className="text-slate-400 text-sm mt-0.5">{job.company || 'Company not disclosed'}</p>
                    </div>
                  </div>

                  {/* Location */}
                  <div className="flex items-center gap-2 text-slate-400 mb-3 ml-8">
                    <MapPin className="w-4 h-4" />
                    <span className="text-sm">{job.location}</span>
                  </div>

                  {/* Job Type and Time */}
                  <div className="flex flex-wrap gap-2 ml-8 mb-3">
                    {job.contract_type && (
                      <span className="text-xs px-2.5 py-1 bg-indigo-500/20 text-indigo-300 rounded-full border border-indigo-500/30">
                        {formatJobLabel(job.contract_type)}
                      </span>
                    )}
                    {job.contract_time && (
                      <span className="text-xs px-2.5 py-1 bg-purple-500/20 text-purple-300 rounded-full border border-purple-500/30">
                        {formatJobLabel(job.contract_time)}
                      </span>
                    )}
                    {job.category && (
                      <span className="text-xs px-2.5 py-1 bg-slate-500/20 text-slate-300 rounded-full border border-slate-500/30">
                        {job.category}
                      </span>
                    )}
                  </div>

                  {/* Description */}
                  {job.description && (
                    <p className="text-sm text-slate-400 line-clamp-2 ml-8">
                      {job.description}
                    </p>
                  )}
                </div>

                {/* Salary and Actions */}
                <div className="flex flex-col items-start lg:items-end gap-3 lg:border-l lg:border-slate-800/70 lg:pl-6">
                  <div className="flex items-center gap-2 text-indigo-200">
                    <span className="text-base font-semibold">{formatJobSalary(job.salary_min, job.salary_max, job.currency)}</span>
                  </div>

                  {/* Saved Date */}
                  {job.created && (
                    <span className="text-xs text-slate-500">
                      Saved {formatDate(job.created)}
                    </span>
                  )}

                  <div className="flex w-full gap-2 lg:w-auto">
                    <button
                      type="button"
                      onClick={() => openDetails(job)}
                      className="flex flex-1 items-center justify-center gap-2 px-4 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg font-medium text-sm transition hover:from-indigo-500 hover:to-purple-500"
                    >
                      View Job <ArrowUpRight className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => handleUnsave(job.id)}
                      disabled={deletingJobId === job.id}
                      aria-label="Remove from saved"
                      title="Remove from saved"
                      className="flex h-10 w-10 items-center justify-center rounded-lg border border-red-500/30 text-red-400 hover:border-red-400 hover:bg-red-500/10 disabled:opacity-50 transition"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  );
}

export default function SavedJobsPage() {
  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="flex-1 p-6 space-y-6 overflow-y-auto">
          <SavedJobsPageContent />
        </main>
      </div>
    </div>
  );
}
