'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { Mic, MicOff, Send, Loader2, AlertCircle, CheckCircle } from 'lucide-react';
import { analyzeSpeech, SpeechAnalysisResponse } from '@/services/communication';
import { isAuthenticated } from '@/services/auth';

// Web Speech API types — not in default TS lib
interface ISpeechRecognitionEvent {
  resultIndex: number;
  results: { isFinal: boolean; 0: { transcript: string } }[];
}
interface ISpeechRecognition extends EventTarget {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  start(): void;
  stop(): void;
  onresult: ((e: ISpeechRecognitionEvent) => void) | null;
  onerror: ((e: { error: string }) => void) | null;
}
interface ISpeechRecognitionConstructor {
  new(): ISpeechRecognition;
}

function getSpeechRecognition(): ISpeechRecognitionConstructor | null {
  if (typeof window === 'undefined') return null;
  const w = window as Window & {
    SpeechRecognition?: ISpeechRecognitionConstructor;
    webkitSpeechRecognition?: ISpeechRecognitionConstructor;
  };
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null;
}

export default function CommunicationPage() {
  const router = useRouter();
  const [transcript, setTranscript] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<SpeechAnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [micError, setMicError] = useState<string | null>(null);

  const recognitionRef = useRef<ISpeechRecognition | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); }
  }, [router]);

  const startRecording = async () => {
    setMicError(null);
    const SpeechRecognitionClass = getSpeechRecognition();

    if (!SpeechRecognitionClass) {
      setMicError('Speech recognition is not supported in this browser. Please type your speech below.');
      return;
    }

    try {
      await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      setMicError('Microphone access denied. Please enable microphone permission and try again.');
      return;
    }

    const recognition = new SpeechRecognitionClass();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onresult = (event: ISpeechRecognitionEvent) => {
      let final = '';
      for (let i = event.resultIndex; i < event.results.length; i++) {
        if (event.results[i].isFinal) final += event.results[i][0].transcript + ' ';
      }
      if (final) setTranscript((prev) => prev + final);
    };

    recognition.onerror = (event: { error: string }) => {
      setMicError(`Microphone error: ${event.error}`);
      setIsRecording(false);
    };

    recognitionRef.current = recognition;
    recognition.start();
    setIsRecording(true);
  };

  const stopRecording = () => {
    recognitionRef.current?.stop();
    setIsRecording(false);
  };

  const handleAnalyze = async () => {
    if (!transcript.trim()) { setError('Please record or type some speech to analyze.'); return; }
    setLoading(true); setError(null); setResult(null);
    try {
      const res = await analyzeSpeech(transcript);
      setResult(res);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Analysis failed.';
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
              <Mic className="w-6 h-6 text-cyan-400" />
              Communication Practice
            </h2>
            <p className="text-sm text-slate-400 mt-1">Record your speech or type a transcript to get AI analysis.</p>
          </div>

          {micError && (
            <div className="flex items-start gap-2 px-4 py-3 rounded-xl border border-amber-500/30 bg-amber-500/10 text-xs text-amber-300">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />{micError}
            </div>
          )}

          <div className="glass-card p-5 rounded-2xl border border-slate-800 space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm font-semibold text-slate-300">Speech Input</span>
              <button
                onClick={isRecording ? stopRecording : startRecording}
                className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition ${
                  isRecording
                    ? 'bg-red-500/20 border border-red-500/50 text-red-300 hover:bg-red-500/30'
                    : 'gradient-button text-white'
                }`}
              >
                {isRecording
                  ? <><MicOff className="w-4 h-4" /> Stop Recording</>
                  : <><Mic className="w-4 h-4" /> Start Recording</>}
              </button>
            </div>

            {isRecording && (
              <div className="flex items-center gap-2 text-xs text-red-400">
                <span className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
                Recording... speak clearly into your microphone
              </div>
            )}

            <textarea
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder="Your speech transcript will appear here, or type manually..."
              rows={5}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-200 resize-none focus:outline-none focus:border-indigo-500"
            />

            {error && <p className="text-xs text-red-400">{error}</p>}

            <button onClick={handleAnalyze} disabled={loading || !transcript.trim()}
              className="gradient-button px-5 py-2.5 rounded-xl text-white text-sm font-semibold flex items-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed">
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
              Analyze Speech
            </button>
          </div>

          {result && (
            <div className="glass-card p-6 rounded-2xl border border-cyan-500/20 space-y-4">
              <h3 className="text-sm font-bold text-cyan-300 flex items-center gap-2">
                <CheckCircle className="w-4 h-4" /> Analysis Result
              </h3>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {[
                  { label: 'Words/Min',    value: result.words_per_minute },
                  { label: 'Clarity',      value: result.clarity_rating },
                  { label: 'Confidence',   value: `${result.confidence_index}%` },
                  { label: 'Grammar Errors', value: result.grammar_errors },
                ].map(({ label, value }) => (
                  <div key={label} className="bg-slate-900/60 rounded-xl p-3 text-center">
                    <p className="text-xs text-slate-400 mb-1">{label}</p>
                    <p className="text-base font-bold text-slate-200">{value}</p>
                  </div>
                ))}
              </div>
              {result.filler_words_detected.length > 0 && (
                <div>
                  <p className="text-xs text-slate-400 mb-2">Filler Words Detected</p>
                  <div className="flex flex-wrap gap-2">
                    {result.filler_words_detected.map((w) => (
                      <span key={w} className="text-xs px-2.5 py-1 rounded-full bg-amber-500/10 border border-amber-500/30 text-amber-300">&quot;{w}&quot;</span>
                    ))}
                  </div>
                </div>
              )}
              <div className="bg-indigo-950/30 border border-indigo-500/20 rounded-xl p-4">
                <p className="text-xs text-slate-400 mb-1">AI Feedback</p>
                <p className="text-sm text-slate-200">{result.ai_feedback}</p>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
