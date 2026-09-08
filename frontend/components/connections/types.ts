// types.ts — shared types for the Connections game

export type GroupColor = 'yellow' | 'green' | 'blue' | 'purple';

export interface PuzzleGroup {
  category: string;
  color: GroupColor;
  words: string[];
}

export type GameStatus = 'loading' | 'playing' | 'won' | 'lost' | 'already_completed' | 'error';

export interface CompletedGroup {
  category: string;
  color: GroupColor;
  words: string[];
}

// Color palette for each difficulty tier
export const COLOR_STYLES: Record<GroupColor, {
  bg: string;
  border: string;
  text: string;
  badge: string;
  tileSelected: string;
  tileCompleted: string;
  glow: string;
}> = {
  yellow: {
    bg: 'bg-amber-950/40',
    border: 'border-amber-400/50',
    text: 'text-amber-300',
    badge: 'bg-amber-400/20 text-amber-300 border-amber-400/30',
    tileSelected: 'bg-amber-400/25 border-amber-400/70 text-amber-100',
    tileCompleted: 'bg-amber-950/60 border-amber-400/40 text-amber-200',
    glow: 'shadow-amber-500/20',
  },
  green: {
    bg: 'bg-emerald-950/40',
    border: 'border-emerald-400/50',
    text: 'text-emerald-300',
    badge: 'bg-emerald-400/20 text-emerald-300 border-emerald-400/30',
    tileSelected: 'bg-emerald-400/25 border-emerald-400/70 text-emerald-100',
    tileCompleted: 'bg-emerald-950/60 border-emerald-400/40 text-emerald-200',
    glow: 'shadow-emerald-500/20',
  },
  blue: {
    bg: 'bg-cyan-950/40',
    border: 'border-cyan-400/50',
    text: 'text-cyan-300',
    badge: 'bg-cyan-400/20 text-cyan-300 border-cyan-400/30',
    tileSelected: 'bg-cyan-400/25 border-cyan-400/70 text-cyan-100',
    tileCompleted: 'bg-cyan-950/60 border-cyan-400/40 text-cyan-200',
    glow: 'shadow-cyan-500/20',
  },
  purple: {
    bg: 'bg-purple-950/40',
    border: 'border-purple-400/50',
    text: 'text-purple-300',
    badge: 'bg-purple-400/20 text-purple-300 border-purple-400/30',
    tileSelected: 'bg-purple-400/25 border-purple-400/70 text-purple-100',
    tileCompleted: 'bg-purple-950/60 border-purple-400/40 text-purple-200',
    glow: 'shadow-purple-500/20',
  },
};

export function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60).toString().padStart(2, '0');
  const s = (seconds % 60).toString().padStart(2, '0');
  return `${m}:${s}`;
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });
}
