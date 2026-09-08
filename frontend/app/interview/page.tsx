'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { MessageSquare, Play, Send, Loader2, CheckCircle, AlertCircle } from 'lucide-react';
import {
  startInterview, submitAnswer,
  StartInterviewResponse, EvaluationResult
} from '@/services/interview';
import { isAuthenticated } from '@/services/auth';

const INTERVIEW_TYPES = ['HR', 'Technical', 'Behavioral', 'Managerial'];

export default function InterviewPage() {
  const router = useRouter();
  const [interviewType, setInterviewType] = useState('Technical');
  const [targetCompany, setTargetCompany] = useState('');
  const [session, setSession] = useState<StartInterviewResponse | null>(null);
  const [answer, setAnswer] = useState('');
  const [evaluation, setEvaluation] = useState<EvaluationResult | null>(null);
  const [starting, setStarting] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentQuestionId, setCurrentQuestionId] = useState<string>('');
  const [currentQuestion, setCurrentQuestion] = useState<string>('');
  const [finished, setFinished] = useState(false);

  const guard = () => {
    if (!isAuthenticated()) { router.push('/login'); return false; }
    return true;
  };

  const handleStart = async () => {
    if (!guard()) return;
    if (!targetCompany.trim()) { setError('Please enter a target company.'); return; }
    setStarting(true); setError(null);
    try {
      const res = await startInterview({ interview_type: interviewType, target_company: targetCompany });
      setSession(res);
      setCurrentQuestionId(res.first_question.id);
      setCurrentQuestion(res.first_question.question);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to start interview.';
      if (msg.includes('401')) { router.push('/login'); return; }
      setError(msg);
    } finally { setStarting(false); }
  };

  const handleSubmit = async () => {
    if (!guard() || !session) return;
    setSubmitting(true); setError(null);
    try {
      const res = await submitAnswer({
        session_id: session.session_id,
        question_id: currentQuestionId,
        user_transcript_or_text: answer,
      });
      setEvaluation(res.evaluation);
      setAnswer('');
      if (res.evaluation.next_question) {
        setCurrentQuestionId(res.evaluation.next_question.id);
        setCurrentQuestion(res.evaluation.next_question.question);
      } else {
        setFinished(true);
      }
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to submit answer.';
      if (msg.includes('401')) { router.push('/login'); return; }
      setError(msg);
    } finally { setSubmitting(false); }
  };

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="p-6 space-y-6 max-w-3xl mx-auto w-full">
          <div>
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <MessageSquare className="w-6 h-6 text-purple-400" />
              AI Mock Interview
            </h2>
            <p className="text-sm text-slate-400 mt-1">Practice with real-time AI evaluation and feedback.</p>
          </div>

          {!session ? (
            <div className="glass-card p-6 rounded-2xl border border-slate-800 space-y-4">
              <h3 className="text-sm font-semibold text-slate-300">Configure Your Interview</h3>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-400 mb-1">Interview Type</label>
                  <select value={interviewType} onChange={(e) => setInterviewType(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-indigo-500">
                    {INTERVIEW_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-400 mb-1">Target Company</label>
                  <input type="text" value={targetCompany} onChange={(e) => setTargetCompany(e.target.value)}
                    placeholder="e.g. Zoho, TCS, Google"
                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-indigo-500" />
                </div>
              </div>
              {error && <p className="text-xs text-red-400 flex items-center gap-1"><AlertCircle className="w-3.5 h-3.5" />{error}</p>}
              <button onClick={handleStart} disabled={starting}
                className="gradient-button px-6 py-3 rounded-xl text-white font-semibold text-sm flex items-center gap-2 disabled:opacity-50">
                {starting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
                Start Interview
              </button>
            </div>
          ) : finished ? (
            <div className="glass-card p-8 rounded-2xl border border-emerald-500/30 bg-emerald-950/10 text-center space-y-3">
              <CheckCircle className="w-12 h-12 text-emerald-400 mx-auto" />
              <h3 className="text-lg font-bold text-white">Interview Complete!</h3>
              <p className="text-sm text-slate-400">Session: {session.session_id}</p>
              <button onClick={() => { setSession(null); setEvaluation(null); setFinished(false); }}
                className="mt-4 px-5 py-2 rounded-xl border border-slate-700 text-slate-300 text-sm hover:bg-slate-800/40 transition">
                Start New Interview
              </button>
            </div>
          ) : (
            <div className="space-y-5">
              <div className="glass-card p-5 rounded-2xl border border-indigo-500/30 bg-indigo-950/10">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-bold text-indigo-300 uppercase tracking-wider">
                    {session.interview_type} · {session.target_company}
                  </span>
                  <span className="text-xs text-slate-500">Session: {session.session_id}</span>
                </div>
                <p className="text-base font-semibold text-white">{currentQuestion}</p>
              </div>

              {evaluation && (
                <div className="glass-card p-5 rounded-2xl border border-slate-700 space-y-3">
                  <h4 className="text-sm font-bold text-slate-200">Evaluation</h4>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    {[
                      { label: 'Grammar', v: evaluation.grammar_score },
                      { label: 'Confidence', v: evaluation.confidence_score },
                      { label: 'Technical', v: evaluation.technical_accuracy },
                      { label: 'Overall', v: evaluation.overall_question_score },
                    ].map(({ label, v }) => (
                      <div key={label} className="bg-slate-900/60 rounded-xl p-3 text-center">
                        <p className="text-xs text-slate-400 mb-1">{label}</p>
                        <p className="text-lg font-bold text-indigo-300">{v}</p>
                      </div>
                    ))}
                  </div>
                  <p className="text-sm text-slate-300 bg-slate-900/40 rounded-xl p-3">{evaluation.ai_feedback}</p>
                </div>
              )}

              <div className="glass-card p-5 rounded-2xl border border-slate-800 space-y-3">
                <label className="block text-xs font-semibold text-slate-400 uppercase">Your Answer</label>
                <textarea value={answer} onChange={(e) => setAnswer(e.target.value)}
                  placeholder="Type your answer here..."
                  rows={5}
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-200 resize-none focus:outline-none focus:border-indigo-500" />
                {error && <p className="text-xs text-red-400">{error}</p>}
                <button onClick={handleSubmit} disabled={submitting || !answer.trim()}
                  className="gradient-button px-5 py-2.5 rounded-xl text-white text-sm font-semibold flex items-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed">
                  {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                  Submit Answer
                </button>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
