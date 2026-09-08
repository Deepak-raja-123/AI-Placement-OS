'use client';

import React, { ChangeEvent, DragEvent, FormEvent, useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import {
  AlertCircle,
  CheckCircle2,
  FileText,
  Loader2,
  ShieldCheck,
  Sparkles,
  UploadCloud,
} from 'lucide-react';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { CursorSpotlight } from '@/components/common/CursorSpotlight';
import { TiltCard } from '@/components/common/TiltCard';
import { MagneticButton } from '@/components/common/MagneticButton';
import { apiRequest } from '@/services/api';
import { isAuthenticated } from '@/services/auth';

interface ResumeAnalysisResponse {
  id?: number;
  resume_file_url?: string;
  ats_score?: number;
  keyword_match_percentage?: number;
  matched_keywords?: string[];
  missing_keywords?: string[];
  ai_suggestions?: string[];
  created_at?: string;
  [key: string]: unknown;
}

export default function ResumePage() {
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ResumeAnalysisResponse | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }
  }, [router]);

  const handleFileSelection = (nextFile?: File | null) => {
    if (!nextFile) return;

    const isPdfMimeType = nextFile.type === 'application/pdf';
    const isPdfFileName = nextFile.name.toLowerCase().endsWith('.pdf');

    if (!isPdfMimeType && !isPdfFileName) {
      setSelectedFile(null);
      setResult(null);
      setError('Please upload a valid PDF resume.');
      return;
    }

    setError(null);
    setResult(null);
    setSelectedFile(nextFile);
  };

  const onFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    handleFileSelection(event.target.files?.[0] ?? null);
  };

  const onDrop = (event: DragEvent<HTMLLabelElement>) => {
    event.preventDefault();
    setIsDragging(false);
    handleFileSelection(event.dataTransfer.files?.[0] ?? null);
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (!selectedFile) {
      setError('Please select a PDF resume before uploading.');
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await apiRequest<ResumeAnalysisResponse>('/api/v1/resume/analyze', {
        method: 'POST',
        body: formData,
      });

      setResult(response);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Resume analysis failed.';
      const cleaned = message.replace(/^API Error\s+\d+:\s*/i, '').trim();
      setError(cleaned || 'Resume analysis failed. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />

      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />

        <main className="p-4 sm:p-6 lg:p-8">
          <motion.div
            className="mx-auto max-w-6xl space-y-6"
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.35, ease: 'easeOut' }}
          >
            <div className="glass-panel rounded-3xl border border-slate-800/80 p-5 sm:p-7">
              <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.22em] text-indigo-300">Resume Intelligence</p>
                  <h1 className="mt-2 text-2xl font-bold text-white sm:text-3xl">Analyze your resume with AI</h1>
                </div>
                <div className="inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1.5 text-xs font-medium text-emerald-300">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Secure & authenticated
                </div>
              </div>
            </div>

            <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
              <motion.section
                className="rounded-3xl"
                initial={{ opacity: 0, x: -12 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: 0.05 }}
              >
                <TiltCard className="block h-full">
                  <CursorSpotlight className="glass-card rounded-3xl border border-slate-800/80 p-5 sm:p-6 h-full">
                    <div className="mb-5 flex items-center gap-3">
                      <div className="rounded-xl bg-indigo-500/15 p-2.5 text-indigo-300">
                        <FileText className="h-5 w-5" />
                      </div>
                      <div>
                        <h2 className="text-lg font-semibold text-white">Upload resume</h2>
                        <p className="text-sm text-slate-400">PDF only • analysis is powered by the existing backend API</p>
                      </div>
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-5">
                      <label
                        onDragOver={(event) => {
                          event.preventDefault();
                          setIsDragging(true);
                        }}
                        onDragLeave={() => setIsDragging(false)}
                        onDrop={onDrop}
                        className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border border-dashed p-6 text-center transition ${
                          isDragging
                            ? 'border-indigo-400 bg-indigo-500/10'
                            : 'border-slate-700 bg-slate-900/40 hover:border-indigo-500/50 hover:bg-slate-900/60'
                        }`}
                      >
                        <input
                          ref={fileInputRef}
                          type="file"
                          accept=".pdf,application/pdf"
                          className="hidden"
                          onChange={onFileChange}
                        />

                        <div className="mb-3 rounded-full bg-slate-800 p-3 text-indigo-300">
                          <UploadCloud className="h-6 w-6" />
                        </div>

                        <p className="text-sm font-medium text-slate-200">
                          {selectedFile ? 'Replace selected PDF' : 'Click to choose a PDF or drag and drop'}
                        </p>
                        <p className="mt-1 text-xs text-slate-400">Maximum file size is handled by the backend upload endpoint</p>
                      </label>

                      <div className="rounded-xl border border-slate-800 bg-slate-950/40 px-3 py-3 text-sm text-slate-300">
                        <span className="text-slate-400">Selected file: </span>
                        <span className="font-medium text-slate-100">
                          {selectedFile ? selectedFile.name : 'No file selected'}
                        </span>
                      </div>

                      {error && (
                        <div className="flex items-start gap-3 rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
                          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                          <span>{error}</span>
                        </div>
                      )}

                      <MagneticButton className="block w-full">
                        <button
                          type="submit"
                          disabled={isUploading || !selectedFile}
                          className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-900/20 transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-60"
                        >
                          {isUploading ? (
                            <>
                              <Loader2 className="h-4 w-4 animate-spin" />
                              Uploading and analyzing...
                            </>
                          ) : (
                            <>
                              <Sparkles className="h-4 w-4" />
                              Analyze Resume
                            </>
                          )}
                        </button>
                      </MagneticButton>
                    </form>
                  </CursorSpotlight>
                </TiltCard>
              </motion.section>

              <motion.section
                className="rounded-3xl"
                initial={{ opacity: 0, x: 12 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: 0.08 }}
              >
                <TiltCard className="block h-full">
                  <CursorSpotlight className="glass-card rounded-3xl border border-slate-800/80 p-5 sm:p-6 h-full">
                    <h2 className="text-lg font-semibold text-white">Result</h2>

                    {!result && !error && !isUploading && (
                      <div className="mt-6 rounded-2xl border border-slate-800 bg-slate-950/40 p-5 text-sm text-slate-400">
                        No analysis has been run yet. Upload a PDF to view the backend response.
                      </div>
                    )}

                    {isUploading && (
                      <div className="mt-6 flex items-center gap-3 rounded-2xl border border-indigo-500/20 bg-indigo-500/5 p-5 text-sm text-indigo-200">
                        <Loader2 className="h-5 w-5 animate-spin" />
                        Sending your resume to the backend for ATS analysis...
                      </div>
                    )}

                    {result && (
                      <div className="mt-5 space-y-5">
                        <div className="flex items-center gap-2 rounded-xl border border-emerald-500/20 bg-emerald-500/10 px-3 py-2 text-sm text-emerald-300">
                          <CheckCircle2 className="h-4 w-4" />
                          Resume analysis completed successfully
                        </div>

                        <div className="grid gap-3 sm:grid-cols-2">
                          <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3">
                            <p className="text-[11px] uppercase tracking-[0.18em] text-slate-500">ATS Score</p>
                            <p className="mt-2 text-2xl font-bold text-white">{result.ats_score ?? 0}</p>
                          </div>
                          <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-3">
                            <p className="text-[11px] uppercase tracking-[0.18em] text-slate-500">Keyword Match</p>
                            <p className="mt-2 text-2xl font-bold text-white">{result.keyword_match_percentage ?? 0}%</p>
                          </div>
                        </div>

                        <div className="space-y-3 rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
                          <h3 className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">Matched Keywords</h3>
                          <div className="flex flex-wrap gap-2">
                            {(result.matched_keywords ?? []).length > 0 ? (
                              (result.matched_keywords ?? []).map((keyword) => (
                                <span key={keyword} className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs text-emerald-300">
                                  {keyword}
                                </span>
                              ))
                            ) : (
                              <span className="text-sm text-slate-400">No matched keywords returned.</span>
                            )}
                          </div>
                        </div>

                        <div className="space-y-3 rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
                          <h3 className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">Missing Keywords</h3>
                          <div className="flex flex-wrap gap-2">
                            {(result.missing_keywords ?? []).length > 0 ? (
                              (result.missing_keywords ?? []).map((keyword) => (
                                <span key={keyword} className="rounded-full border border-amber-500/30 bg-amber-500/10 px-2.5 py-1 text-xs text-amber-300">
                                  {keyword}
                                </span>
                              ))
                            ) : (
                              <span className="text-sm text-slate-400">No missing keywords returned.</span>
                            )}
                          </div>
                        </div>

                        <div className="space-y-3 rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
                          <h3 className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">AI Suggestions</h3>
                          <ul className="space-y-2 text-sm text-slate-300">
                            {(result.ai_suggestions ?? []).length > 0 ? (
                              (result.ai_suggestions ?? []).map((suggestion, index) => (
                                <li key={`${suggestion}-${index}`} className="flex gap-2">
                                  <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-indigo-400" />
                                  <span>{suggestion}</span>
                                </li>
                              ))
                            ) : (
                              <li className="text-slate-400">No suggestions returned.</li>
                            )}
                          </ul>
                        </div>

                        <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
                          <h3 className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">Backend response</h3>
                          <pre className="mt-3 overflow-x-auto whitespace-pre-wrap break-words rounded-xl bg-slate-950 p-3 text-xs text-slate-200">
                            {JSON.stringify(result, null, 2)}
                          </pre>
                        </div>
                      </div>
                    )}
                  </CursorSpotlight>
                </TiltCard>
              </motion.section>
            </div>
          </motion.div>
        </main>
      </div>
    </div>
  );
}
