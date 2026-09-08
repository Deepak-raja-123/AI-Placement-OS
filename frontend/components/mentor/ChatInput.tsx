'use client';

import { Send } from 'lucide-react';

interface ChatInputProps {
  input: string;
  setInput: (v: string) => void;
  handleSend: () => void;
  isLoading: boolean;
}

export function ChatInput({ input, setInput, handleSend, isLoading }: ChatInputProps) {
  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="glass-card border border-slate-700/60 rounded-2xl p-3 flex items-end gap-3 mt-4">
      <textarea
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={onKeyDown}
        placeholder="Ask your AI coach anything... (Enter to send)"
        rows={2}
        disabled={isLoading}
        className="flex-1 bg-transparent text-sm text-slate-200 placeholder-slate-500 resize-none focus:outline-none disabled:opacity-50"
      />
      <button
        onClick={handleSend}
        disabled={isLoading || !input.trim()}
        className="gradient-button p-2.5 rounded-xl text-white disabled:opacity-40 disabled:cursor-not-allowed shrink-0"
      >
        <Send className="w-4 h-4" />
      </button>
    </div>
  );
}
