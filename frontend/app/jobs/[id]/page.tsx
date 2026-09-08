'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { ArrowLeft, ArrowUpRight, Bookmark, BookmarkCheck, Briefcase, MapPin } from 'lucide-react';
import { getSavedJob, Job, saveJob, unsaveJob } from '@/services/jobs';
import { formatJobLabel, formatJobSalary } from '@/utils/jobFormatters';

export default function JobDetailsPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const jobId = decodeURIComponent(params.id);
  const [job, setJob] = useState<Job | null>(null);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const localJob = sessionStorage.getItem(`job:${jobId}`);
    if (localJob) setJob(JSON.parse(localJob) as Job);
    getSavedJob(jobId).then((savedJob) => { setJob(savedJob); setSaved(true); }).catch(() => undefined);
  }, [jobId]);

  if (!job) {
    return <main className="min-h-screen bg-slate-950 p-8 text-slate-400">{error || 'Loading job details...'}</main>;
  }

  const toggleSave = async () => {
    try {
      if (saved) await unsaveJob(job.id);
      else await saveJob(job);
      setSaved(!saved);
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : 'Could not update saved job.');
    }
  };

  return (
    <main className="min-h-screen bg-slate-950 px-4 py-8 text-white sm:px-8">
      <div className="mx-auto max-w-4xl">
        <button type="button" onClick={() => router.back()} className="mb-8 flex items-center gap-2 text-sm text-slate-400 hover:text-white"><ArrowLeft className="h-4 w-4" /> Back to jobs</button>
        <section className="glass-panel rounded-xl border border-slate-800/80 p-6 sm:p-8">
          <div className="flex flex-col gap-5 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <Briefcase className="mb-4 h-7 w-7 text-indigo-400" />
              <h1 className="text-2xl font-bold sm:text-3xl">{job.title}</h1>
              <p className="mt-2 text-slate-400">{job.company || 'Company not disclosed'}</p>
              <p className="mt-3 flex items-center gap-2 text-sm text-slate-400"><MapPin className="h-4 w-4" />{job.location || 'Location not disclosed'}</p>
            </div>
            <div className="text-left sm:text-right"><p className="text-lg font-semibold text-indigo-200">{formatJobSalary(job.salary_min, job.salary_max, job.currency)}</p>{typeof job.match_score === 'number' && <p className="mt-2 text-emerald-300">{job.match_score}% AI match</p>}</div>
          </div>
          <div className="mt-6 flex flex-wrap gap-2">{job.contract_type && <span className="rounded-md bg-indigo-500/15 px-3 py-1 text-xs text-indigo-200">{formatJobLabel(job.contract_type)}</span>}{job.contract_time && <span className="rounded-md bg-purple-500/15 px-3 py-1 text-xs text-purple-200">{formatJobLabel(job.contract_time)}</span>}</div>
          <div className="mt-8 grid gap-6 lg:grid-cols-[1fr_260px]">
            <div><h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300">Job description</h2><p className="mt-3 whitespace-pre-line text-sm leading-7 text-slate-400">{job.description || 'No description was provided by the source.'}</p>{(job.matched_skills?.length || job.missing_skills?.length) ? <><h2 className="mt-8 text-sm font-semibold uppercase tracking-wide text-slate-300">Skill gap analysis</h2><div className="mt-3 flex flex-wrap gap-2">{(job.matched_skills || []).map((skill) => <span key={skill} className="rounded-md bg-emerald-500/10 px-2 py-1 text-xs text-emerald-300">Matched: {skill}</span>)}{(job.missing_skills || []).map((skill) => <span key={skill} className="rounded-md bg-amber-500/10 px-2 py-1 text-xs text-amber-300">Learn: {skill}</span>)}</div></> : null}</div>
            <aside className="h-fit rounded-lg border border-slate-800 bg-slate-900/40 p-4"><p className="text-sm text-slate-300">{job.recommendation || 'Complete your profile to see a personalized recommendation.'}</p><div className="mt-5 flex gap-2"><button type="button" onClick={toggleSave} className="flex flex-1 items-center justify-center gap-2 rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-200 hover:border-indigo-400">{saved ? <BookmarkCheck className="h-4 w-4" /> : <Bookmark className="h-4 w-4" />}{saved ? 'Saved' : 'Save'}</button>{job.redirect_url && <a href={job.redirect_url} target="_blank" rel="noopener noreferrer" className="flex flex-1 items-center justify-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-sm font-medium hover:bg-indigo-500">Apply <ArrowUpRight className="h-4 w-4" /></a>}</div>{error && <p className="mt-3 text-xs text-red-300">{error}</p>}<p className="mt-4 text-[11px] text-slate-600">Source: Adzuna</p></aside>
          </div>
        </section>
      </div>
    </main>
  );
}