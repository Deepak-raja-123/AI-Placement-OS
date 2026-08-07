import Link from 'next/link';
import { ArrowRight, Bot, Sparkles, Target, Zap } from 'lucide-react';

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 flex flex-col justify-center items-center relative overflow-hidden px-4">
      {/* Background Lights */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-indigo-600/20 blur-[120px] rounded-full pointer-events-none" />
      <div className="absolute top-1/3 left-1/3 -translate-x-1/2 -translate-y-1/2 w-[350px] h-[350px] bg-purple-600/15 blur-[100px] rounded-full pointer-events-none" />

      <div className="max-w-4xl text-center space-y-8 z-10">
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass-card border border-indigo-500/30 text-indigo-300 text-xs font-semibold tracking-wide">
          <Sparkles className="w-4 h-4 text-indigo-400 animate-pulse" />
          NEXT-GEN AI PLACEMENT COACHING PLATFORM
        </div>

        <h1 className="text-5xl sm:text-7xl font-extrabold tracking-tight text-white leading-tight">
          Master Your Placement with <span className="gradient-text">AI Placement OS</span>
        </h1>

        <p className="text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed">
          Personalized roadmaps, real-time AI mock interviews, automated ATS resume optimization, and company-specific training tailored specifically for your target dream package.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center pt-4">
          <Link
            href="/onboarding"
            className="w-full sm:w-auto px-8 py-4 rounded-xl gradient-button text-white font-semibold flex items-center justify-center gap-2 shadow-xl shadow-indigo-600/25"
          >
            <span>Start Free AI Onboarding</span>
            <ArrowRight className="w-5 h-5" />
          </Link>
          <Link
            href="/login"
            className="w-full sm:w-auto px-8 py-4 rounded-xl glass-card text-slate-200 font-semibold border border-slate-700/80 hover:bg-slate-800/60 transition flex items-center justify-center"
          >
            Sign In to Dashboard
          </Link>
        </div>

        {/* Feature Highlights Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 pt-12 text-left">
          <div className="glass-card p-6 rounded-2xl border border-slate-800">
            <Target className="w-8 h-8 text-indigo-400 mb-3" />
            <h3 className="text-slate-100 font-semibold mb-1">Tailored Roadmaps</h3>
            <p className="text-slate-400 text-sm">Adaptive learning timelines tuned to your exact college year and dream package.</p>
          </div>
          <div className="glass-card p-6 rounded-2xl border border-slate-800">
            <Bot className="w-8 h-8 text-purple-400 mb-3" />
            <h3 className="text-slate-100 font-semibold mb-1">AI Mock Interviews</h3>
            <p className="text-slate-400 text-sm">Real-time technical and HR evaluations with instant feedback on grammar & accuracy.</p>
          </div>
          <div className="glass-card p-6 rounded-2xl border border-slate-800">
            <Zap className="w-8 h-8 text-cyan-400 mb-3" />
            <h3 className="text-slate-100 font-semibold mb-1">Readiness Score</h3>
            <p className="text-slate-400 text-sm">Live analytics measuring your exact probability of clearing target companies.</p>
          </div>
        </div>
      </div>
    </main>
  );
}