'use client';

import { useEffect, useRef, useState } from 'react';

export type PointerMode = 'mouse' | 'touch' | 'pen' | 'unknown';

export function useCursorPosition() {
  const [pointerEnabled, setPointerEnabled] = useState(false);
  const [pointerType, setPointerType] = useState<PointerMode>('unknown');
  const positionRef = useRef({ x: 0, y: 0 });
  const mouseTimestampRef = useRef(0);

  useEffect(() => {
    if (typeof window === 'undefined') return;

    const mediaQuery = window.matchMedia('(hover: hover) and (pointer: fine)');

    const updatePointerState = (event: PointerEvent) => {
      positionRef.current.x = event.clientX;
      positionRef.current.y = event.clientY;

      if (event.pointerType === 'mouse') {
        setPointerType('mouse');
        setPointerEnabled(true);
        mouseTimestampRef.current = performance.now();
        return;
      }

      if (event.pointerType === 'pen') {
        setPointerType('pen');
        setPointerEnabled(false);
        return;
      }

      if (event.pointerType === 'touch') {
        const now = performance.now();
        if (now - mouseTimestampRef.current < 180) {
          setPointerType('mouse');
          setPointerEnabled(true);
          return;
        }

        setPointerType('touch');
        setPointerEnabled(false);
      }
    };

    const handleLeave = () => {
      setPointerEnabled(false);
    };

    const syncFromMatchMedia = () => {
      if (!mediaQuery.matches) {
        setPointerEnabled(false);
        setPointerType('touch');
        return;
      }

      if (pointerType !== 'mouse') {
        setPointerType('unknown');
      }
    };

    if (!mediaQuery.matches) {
      syncFromMatchMedia();
      return;
    }

    window.addEventListener('pointermove', updatePointerState, { passive: true });
    window.addEventListener('pointerdown', updatePointerState, { passive: true });
    window.addEventListener('pointerleave', handleLeave);
    mediaQuery.addEventListener?.('change', syncFromMatchMedia);

    return () => {
      window.removeEventListener('pointermove', updatePointerState);
      window.removeEventListener('pointerdown', updatePointerState);
      window.removeEventListener('pointerleave', handleLeave);
      mediaQuery.removeEventListener?.('change', syncFromMatchMedia);
    };
  }, [pointerType]);

  return {
    positionRef,
    pointerEnabled,
    pointerType,
  };
}
