'use client';

import { useReducedMotion } from 'framer-motion';
import type { PointerEvent, ReactNode } from 'react';

interface CursorSpotlightProps {
  children: ReactNode;
  className?: string;
  disabled?: boolean;
}

export function CursorSpotlight({ children, className = '', disabled = false }: CursorSpotlightProps) {
  const reducedMotion = useReducedMotion();

  const updateCursorPosition = (event: PointerEvent<HTMLDivElement>) => {
    if (disabled || reducedMotion) return;

    const rect = event.currentTarget.getBoundingClientRect();
    const x = ((event.clientX - rect.left) / rect.width) * 100;
    const y = ((event.clientY - rect.top) / rect.height) * 100;

    event.currentTarget.style.setProperty('--mouse-x', `${x}%`);
    event.currentTarget.style.setProperty('--mouse-y', `${y}%`);
  };

  const resetCursorPosition = (event: PointerEvent<HTMLDivElement>) => {
    event.currentTarget.style.setProperty('--mouse-x', '50%');
    event.currentTarget.style.setProperty('--mouse-y', '50%');
  };

  if (disabled || reducedMotion) {
    return <div className={className}>{children}</div>;
  }

  return (
    <div
      className={`cursor-spotlight ${className}`.trim()}
      onPointerMove={updateCursorPosition}
      onPointerLeave={resetCursorPosition}
      onPointerEnter={updateCursorPosition}
      style={{
        ['--mouse-x' as string]: '50%',
        ['--mouse-y' as string]: '50%',
      }}
    >
      {children}
    </div>
  );
}
