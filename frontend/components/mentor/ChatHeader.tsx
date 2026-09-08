'use client';

import { Bot, Sparkles } from 'lucide-react';

export function ChatHeader() {
  return (
    <div className="glass-card p-4 rounded-2xl border border-indigo-500/20 mb-4 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center shadow-lg shadow-indigo-500/30">
          <Bot className="w-6 h-6 text-white" />
        </div>
        <div>
          <h2 className="text-base font-bold text-white">AI Placement Coach</h2>
          <p className="text-xs text-emerald-400 flex items-center gap-1">
            <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full inline-block animate-pulse" />
            Online • Powered by Gemini AI
          </p>
        </div>
      </div>
      <div className="flex items-center gap-2 text-xs text-slate-400 bg-indigo-500/10 border border-indigo-500/20 px-3 py-1.5 rounded-full">
        <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
        <span>Context-aware responses</span>
      </div>
    </div>
  );
}
