'use client';

import { MagneticButton } from '@/components/common/MagneticButton';

interface SuggestionCardProps {
  suggestions: string[];
  onSelect: (text: string) => void;
}

export function SuggestionCard({ suggestions, onSelect }: SuggestionCardProps) {
  if (!suggestions.length) return null;

  return (
    <div className="flex flex-wrap gap-2 mt-3">
      {suggestions.map((s) => (
        <MagneticButton key={s} className="inline-flex">
          <button
            type="button"
            onClick={() => onSelect(s)}
            className="text-xs px-3 py-1.5 rounded-full glass-card border border-indigo-500/30 text-indigo-300 hover:border-indigo-400/60 hover:text-indigo-200 transition"
          >
            {s}
          </button>
        </MagneticButton>
      ))}
    </div>
  );
}
