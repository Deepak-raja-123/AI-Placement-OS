'use client';

import React, { useEffect, useState, useCallback, Suspense } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import {
  Briefcase, MapPin, Loader2, AlertCircle, Search, ChevronLeft, ChevronRight,
  Clock, DollarSign, Bookmark, BookmarkCheck, ArrowUpRight
} from 'lucide-react';
import { getSavedJobs, searchJobs, saveJob, unsaveJob, Job } from '@/services/jobs';
import { isAuthenticated } from '@/services/auth';
import { formatJobLabel, formatJobSalary } from '@/utils/jobFormatters';
import { ApiError } from '@/services/api';

function JobsPageContent() {
  const router = useRouter();
  const searchParams = useSearchParams();

  // Search state
  const [keyword, setKeyword] = useState(searchParams.get('keyword') || '');
  const [location, setLocation] = useState(searchParams.get('location') || '');

  // Filter state
  const [fullTime, setFullTime] = useState(searchParams.get('full_time') === 'true');
  const [permanent, setPermanent] = useState(searchParams.get('permanent') === 'true');
  const [salaryMin, setSalaryMin] = useState(searchParams.get('salary_min') || '');
  const [sortBy, setSortBy] = useState(searchParams.get('sort_by') || 'date');
  const [countryCode, setCountryCode] = useState(
    searchParams.get('country_code') || 'in'
  );

  // Results state
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasSearched, setHasSearched] = useState(false);
  const [savedJobIds, setSavedJobIds] = useState<Set<string>>(new Set());
  const [savingJobId, setSavingJobId] = useState<string | null>(null);

  // Pagination state
  const [currentPage, setCurrentPage] = useState(
    parseInt(searchParams.get('page') || '1', 10)
  );
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);
  const rankedJobs = [...jobs].sort((first, second) => (second.match_score ?? 0) - (first.match_score ?? 0));

  // Check authentication
  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
    }
  }, [router]);

  useEffect(() => {
    getSavedJobs().then((saved) => setSavedJobIds(new Set(saved.map((job) => job.id)))).catch(() => undefined);
  }, []);

  // Perform search
  const performSearch = useCallback(
    async (page = 1) => {
      setLoading(true);
      setError(null);
      setCurrentPage(page);

      const detectedCountry = location.trim() ? 'in' : countryCode || 'in';
      setCountryCode(detectedCountry);

      try {
        const response = await searchJobs({
          keyword: keyword || undefined,
          location: location || undefined,
          page,
          results_per_page: 10,
          full_time: fullTime ? true : undefined,
          permanent: permanent ? true : undefined,
          salary_min: salaryMin ? parseInt(salaryMin, 10) : undefined,
          sort_by: sortBy || undefined,
          country_code: detectedCountry,
        });

        setJobs(response.jobs);
        setTotal(response.total);
        setTotalPages(response.pages);
        setHasSearched(true);

        // Update URL with search params
        const params = new URLSearchParams();
        if (keyword) params.append('keyword', keyword);
        if (location) params.append('location', location);
        if (fullTime) params.append('full_time', 'true');
        if (permanent) params.append('permanent', 'true');
        if (salaryMin) params.append('salary_min', salaryMin);
        if (sortBy) params.append('sort_by', sortBy);
        if (detectedCountry !== 'in')
          params.append('country_code', detectedCountry);
        params.append('page', page.toString());

        const queryString = params.toString();
        router.push(queryString ? `/jobs?${queryString}` : '/jobs');
      } catch (err) {
        const status = err instanceof ApiError ? err.status : null;
        const msg = err instanceof Error ? err.message : 'Failed to load jobs.';
        if (status === 401 || status === 403) {
          setError('Your session has expired. Please sign in again to search jobs.');
        } else if (status === 422) {
          setError('The search filters are invalid. Please check them and try again.');
        } else if (status === 500) {
          setError('The job service is temporarily unavailable. Please try again.');
        } else {
          setError(msg);
        }
        setHasSearched(true);
      } finally {
        setLoading(false);
      }
    },
    [keyword, location, fullTime, permanent, salaryMin, sortBy, countryCode, router]
  );

  // Perform search on mount if there are search params
  useEffect(() => {
    if (keyword || location || fullTime || permanent || salaryMin || searchParams.get('sort_by')) {
      performSearch(currentPage);
    }
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setCurrentPage(1);
    performSearch(1);
  };

  const handleClearFilters = () => {
    setKeyword('');
    setLocation('');
    setFullTime(false);
    setPermanent(false);
    setSalaryMin('');
    setSortBy('date');
    setCountryCode('in');
    setJobs([]);
    setHasSearched(false);
    setError(null);
    router.push('/jobs');
  };

  const handleSave = async (job: Job) => {
    setSavingJobId(job.id);
    try {
      if (savedJobIds.has(job.id)) {
        await unsaveJob(job.id);
        setSavedJobIds((current) => {
          const next = new Set(current);
          next.delete(job.id);
          return next;
        });
      } else {
        await saveJob(job);
        setSavedJobIds((current) => new Set(current).add(job.id));
      }
    } finally {
      setSavingJobId(null);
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
      const now = new Date();
      const diffMs = now.getTime() - date.getTime();
      const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

      if (diffDays === 0) return 'Today';
      if (diffDays === 1) return 'Yesterday';
      if (diffDays < 7) return `${diffDays} days ago`;
      if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`;
      return `${Math.floor(diffDays / 30)} months ago`;
    } catch {
      return dateString;
    }
  };

  return (
    <>
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white flex items-center gap-2">
          <Briefcase className="w-8 h-8 text-amber-400" />
          Job Portal
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Discover opportunities matched to your career goals.
        </p>
      </div>

      {/* Search and Filters */}
      <form
        onSubmit={handleSearch}
        className="glass-panel border border-slate-800/80 p-4 space-y-3 rounded-xl"
      >
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
          {/* Job Keyword */}
          <div>
            <label className="block text-xs font-medium uppercase tracking-wide text-slate-400 mb-1.5">
              Job Title / Keyword
            </label>
            <input
              type="text"
              value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              placeholder="e.g., Python Developer"
              className="w-full px-3 py-2 bg-slate-900/50 border border-slate-700/50 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 transition"
            />
          </div>

          {/* Location */}
          <div>
            <label className="block text-xs font-medium uppercase tracking-wide text-slate-400 mb-1.5">
              Location
            </label>
            <input
              type="text"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="e.g., Coimbatore"
              className="w-full px-3 py-2 bg-slate-900/50 border border-slate-700/50 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 transition"
            />
          </div>

          {/* Minimum Salary */}
          <div>
            <label className="block text-xs font-medium uppercase tracking-wide text-slate-400 mb-1.5">
              Minimum Salary (₹)
            </label>
            <input
              type="number"
              value={salaryMin}
              onChange={(e) => setSalaryMin(e.target.value)}
              placeholder="e.g., 30000"
              className="w-full px-3 py-2 bg-slate-900/50 border border-slate-700/50 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 transition"
            />
          </div>

          {/* Sort By */}
          <div>
            <label className="block text-xs font-medium uppercase tracking-wide text-slate-400 mb-1.5">
              Sort By
            </label>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="w-full px-3 py-2 bg-slate-900/50 border border-slate-700/50 rounded-lg text-white focus:outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 transition"
            >
              <option value="date">Most Recent</option>
              <option value="salary">Salary</option>
              <option value="relevance">Relevance</option>
            </select>
          </div>
        </div>

        {/* Checkboxes */}
        <div className="flex flex-wrap gap-5 items-center">
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={fullTime}
              onChange={(e) => setFullTime(e.target.checked)}
              className="w-4 h-4 rounded border-slate-600 text-indigo-500 focus:ring-indigo-500 accent-indigo-500"
            />
            <span className="text-sm text-slate-300">Full-time</span>
          </label>

          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={permanent}
              onChange={(e) => setPermanent(e.target.checked)}
              className="w-4 h-4 rounded border-slate-600 text-indigo-500 focus:ring-indigo-500 accent-indigo-500"
            />
            <span className="text-sm text-slate-300">Permanent</span>
          </label>
        </div>

        {/* Buttons */}
        <div className="flex gap-3 pt-1">
          <button
            type="submit"
            disabled={loading}
              className="flex items-center gap-2 px-5 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white rounded-lg font-medium transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Search className="w-4 h-4" />
            Search Jobs
          </button>

          {hasSearched && (
            <button
              type="button"
              onClick={handleClearFilters}
              className="px-4 py-2 bg-transparent hover:bg-slate-800/60 text-slate-400 rounded-lg font-medium transition"
            >
              Clear Filters
            </button>
          )}
        </div>
      </form>

      {/* Error State */}
      {error && (
        <div className="flex gap-3 p-4 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400">
          <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-medium">Error loading jobs</p>
            <p className="text-sm text-red-300/80">{error}</p>
          </div>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="flex flex-col items-center justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-indigo-500 mb-3" />
          <span className="text-slate-400">Searching jobs...</span>
        </div>
      )}

      {/* Empty State */}
      {!loading && hasSearched && jobs.length === 0 && !error && (
        <div className="flex flex-col items-center justify-center py-12 text-center">
          <Briefcase className="w-12 h-12 text-slate-600 mb-4 opacity-50" />
          <p className="text-lg font-medium text-slate-300">
            No jobs found{location.trim() ? ` in ${location.trim()}` : ''}
          </p>
          <p className="text-sm text-slate-400 mt-1 max-w-md">
            We couldn't find opportunities matching your current filters. Try removing the salary filter, using a broader location, or changing the job keyword.
          </p>
        </div>
      )}

      {/* Results Info */}
      {!loading && hasSearched && jobs.length > 0 && (
        <div className="flex items-center justify-between border-b border-slate-800/70 pb-3">
          <span className="text-sm font-medium text-slate-300">{total} jobs found</span>
          {total > jobs.length && <span className="text-xs text-slate-500">Showing {jobs.length} on this page</span>}
        </div>
      )}

      {/* Job Cards */}
      {!loading && jobs.length > 0 && (
        <div className="space-y-4">
          <div className="border-l-2 border-indigo-500 pl-3">
            <p className="text-sm font-semibold text-white">Recommended For You</p>
            <p className="text-xs text-slate-500">Ranked using your profile and the roles in this search.</p>
          </div>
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
                      <span className="text-xs px-2.5 py-1 bg-purple-500/20 text-purple-300 rounded-full border border-purple-500/30 flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {formatJobLabel(job.contract_time)}
                      </span>
                    )}
                  </div>

                  {/* Description */}
                  {job.description && (
                    <p className="text-sm text-slate-400 line-clamp-2 ml-8">
                      {job.description}
                    </p>
                  )}
                  {(job.matched_skills?.length || job.missing_skills?.length) ? (
                    <div className="ml-8 mt-3 flex flex-wrap gap-1.5">
                      {(job.matched_skills || []).slice(0, 5).map((skill) => (
                        <span key={`matched-${skill}`} className="rounded-md bg-emerald-500/10 px-2 py-1 text-[11px] text-emerald-300">{skill}</span>
                      ))}
                      {(job.missing_skills || []).slice(0, 3).map((skill) => (
                        <span key={`missing-${skill}`} className="rounded-md bg-amber-500/10 px-2 py-1 text-[11px] text-amber-300">Gap: {skill}</span>
                      ))}
                    </div>
                  ) : null}
                                  {job.why_matches?.length ? (
                                    <p className="ml-8 mt-3 text-xs text-slate-500">{job.why_matches[0]}</p>
                                  ) : null}
                </div>

                {/* Salary and action */}
                <div className="flex flex-col items-start lg:items-end gap-3 lg:border-l lg:border-slate-800/70 lg:pl-6">
                  {typeof job.match_score === 'number' && (
                    <div className="text-right">
                      <span className="text-xs uppercase tracking-wide text-slate-500">AI match</span>
                      <p className="text-xl font-bold text-emerald-300">{job.match_score}%</p>
                    </div>
                  )}
                  <div className="flex items-center gap-2 text-indigo-200">
                    <DollarSign className="w-4 h-4 text-indigo-400" />
                    <span className="text-base font-semibold">{formatJobSalary(job.salary_min, job.salary_max, job.currency)}</span>
                  </div>
                  {/* Posted Date */}
                  {job.created && (
                    <span className="text-xs text-slate-500">
                      {formatDate(job.created)}
                    </span>
                  )}

                  <div className="flex w-full gap-2 lg:w-auto">
                    <button type="button" onClick={() => openDetails(job)} className="flex flex-1 items-center justify-center gap-2 px-4 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg font-medium text-sm transition hover:from-indigo-500 hover:to-purple-500">
                      View Job <ArrowUpRight className="w-4 h-4" />
                    </button>
                    <button type="button" onClick={() => handleSave(job)} disabled={savingJobId === job.id} aria-label={savedJobIds.has(job.id) ? 'Unsave job' : 'Save job'} title={savedJobIds.has(job.id) ? 'Unsave job' : 'Save job'} className="flex h-10 w-10 items-center justify-center rounded-lg border border-slate-700 text-slate-300 hover:border-indigo-400 hover:text-indigo-300 disabled:opacity-50">
                      {savedJobIds.has(job.id) ? <BookmarkCheck className="h-4 w-4" /> : <Bookmark className="h-4 w-4" />}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {!loading && jobs.length > 0 && totalPages > 1 && (
        <div className="flex items-center justify-center gap-4 py-6">
          <button
            onClick={() => performSearch(currentPage - 1)}
            disabled={currentPage === 1 || loading}
            className="flex items-center gap-2 px-4 py-2 bg-slate-800/40 hover:bg-slate-800/60 disabled:opacity-50 disabled:cursor-not-allowed text-slate-300 rounded-lg font-medium transition"
          >
            <ChevronLeft className="w-4 h-4" />
            Previous
          </button>

          <div className="flex items-center gap-2">
            <span className="text-sm text-slate-400">
              Page {currentPage} of {totalPages}
            </span>
          </div>

          <button
            onClick={() => performSearch(currentPage + 1)}
            disabled={currentPage === totalPages || loading}
            className="flex items-center gap-2 px-4 py-2 bg-slate-800/40 hover:bg-slate-800/60 disabled:opacity-50 disabled:cursor-not-allowed text-slate-300 rounded-lg font-medium transition"
          >
            Next
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      )}

      {!loading && hasSearched && jobs.length > 0 && (
        <p className="text-center text-xs text-slate-600 pt-1">Jobs powered by Adzuna</p>
      )}
    </>
  );
}

export default function JobsPage() {
  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="flex-1 p-6 space-y-6 overflow-y-auto">
          <Suspense fallback={<div className="text-slate-400">Loading...</div>}>
            <JobsPageContent />
          </Suspense>
        </main>
      </div>
    </div>
  );
}
