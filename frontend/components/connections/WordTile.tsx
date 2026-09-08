'use client';

import { motion } from 'framer-motion';
import { COLOR_STYLES, GroupColor } from './types';
import { cn } from '@/lib/utils';

interface WordTileProps {
  word: string;
  isSelected: boolean;
  isShaking: boolean;
  isCompleted: boolean;
  completedColor?: GroupColor;
  onToggle: (word: string) => void;
}

export function WordTile({
  word,
  isSelected,
  isShaking,
  isCompleted,
  completedColor,
  onToggle,
}: WordTileProps) {
  const colorStyle = completedColor ? COLOR_STYLES[completedColor] : null;

  return (
    <motion.button
      layout
      onClick={() => !isCompleted && onToggle(word)}
      disabled={isCompleted}
      whileHover={!isCompleted ? { scale: 1.04, y: -2 } : {}}
      whileTap={!isCompleted ? { scale: 0.96 } : {}}
      animate={
        isShaking
          ? {
              x: [-6, 6, -5, 5, -3, 3, 0],
              transition: { duration: 0.4, ease: 'easeInOut' },
            }
          : { x: 0 }
      }
      className={cn(
        'relative flex h-16 w-full items-center justify-center rounded-xl border px-2 text-center text-sm font-bold uppercase tracking-wide transition-all duration-200 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 select-none',
        // Completed state
        isCompleted && colorStyle
          ? `${colorStyle.tileCompleted} cursor-default opacity-80`
          : isSelected
          // Selected state
          ? 'bg-indigo-500/30 border-indigo-400/80 text-indigo-100 shadow-lg shadow-indigo-500/20'
          // Default state
          : 'glass-card border-slate-700/60 text-slate-200 hover:border-indigo-400/50 hover:text-white cursor-pointer',
      )}
      aria-pressed={isSelected}
      aria-label={`Word: ${word}${isCompleted ? ' (completed)' : ''}${isSelected ? ' (selected)' : ''}`}
    >
      {/* Shine overlay for selected */}
      {isSelected && !isCompleted && (
        <motion.span
          className="pointer-events-none absolute inset-0 rounded-xl bg-gradient-to-br from-indigo-400/10 to-transparent"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        />
      )}
      <span className="relative z-10 break-words leading-tight">{word}</span>
    </motion.button>
  );
}
