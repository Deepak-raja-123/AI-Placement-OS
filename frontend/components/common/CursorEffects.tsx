'use client';

import { motion, useReducedMotion } from 'framer-motion';
import { useEffect, useRef, useSyncExternalStore } from 'react';
import { useCursorPosition } from '@/hooks/useCursorPosition';

const TRAIL_COUNT = 4;
const HOVER_FINE_QUERY = '(hover: hover) and (pointer: fine)';

// Subscribes to the "does this device support fine hover" media query
// via useSyncExternalStore instead of copying its value into state
// inside an effect. This keeps the value reactive to real device
// changes (e.g. plugging in a mouse) without ever calling setState
// synchronously in an effect body — there's no local state to set at
// all, so there's nothing for react-hooks/set-state-in-effect to flag.
function subscribeToHoverFine(onChange: () => void) {
  if (typeof window === 'undefined') return () => {};
  const mediaQuery = window.matchMedia(HOVER_FINE_QUERY);
  mediaQuery.addEventListener('change', onChange);
  return () => mediaQuery.removeEventListener('change', onChange);
}

function getHoverFineSnapshot() {
  if (typeof window === 'undefined') return false;
  return window.matchMedia(HOVER_FINE_QUERY).matches;
}

function getHoverFineServerSnapshot() {
  // No matchMedia during SSR — matches the previous behavior where
  // shouldRender started as false (useState(false)) until the client
  // effect ran, so there's no hydration mismatch.
  return false;
}

export function CursorEffects() {
  const reducedMotion = useReducedMotion();
  const { positionRef, pointerEnabled } = useCursorPosition();
  const glowRef = useRef<HTMLDivElement | null>(null);
  const trailRefs = useRef<Array<HTMLSpanElement | null>>([]);
  const animationRef = useRef<number | null>(null);
  const glowPositionRef = useRef({ x: typeof window !== 'undefined' ? window.innerWidth / 2 : 0, y: typeof window !== 'undefined' ? window.innerHeight / 2 : 0 });
  const trailPositionsRef = useRef(
    Array.from({ length: TRAIL_COUNT }, () => ({ x: typeof window !== 'undefined' ? window.innerWidth / 2 : 0, y: typeof window !== 'undefined' ? window.innerHeight / 2 : 0 }))
  );

  const matchesHoverFine = useSyncExternalStore(
    subscribeToHoverFine,
    getHoverFineSnapshot,
    getHoverFineServerSnapshot,
  );

  // Derived directly during render — no effect, no setState, and
  // still recomputes whenever any of its inputs change, exactly like
  // the previous effect-based version did.
  const shouldRender = !reducedMotion && matchesHoverFine && pointerEnabled;

  useEffect(() => {
    if (!shouldRender) return;

    const updateCursor = () => {
      const { x, y } = positionRef.current;
      const currentGlow = glowPositionRef.current;
      const nextX = x || window.innerWidth / 2;
      const nextY = y || window.innerHeight / 2;

      currentGlow.x += (nextX - currentGlow.x) * 0.12;
      currentGlow.y += (nextY - currentGlow.y) * 0.12;

      const root = document.documentElement;
      root.style.setProperty('--cursor-x', `${currentGlow.x}px`);
      root.style.setProperty('--cursor-y', `${currentGlow.y}px`);

      if (glowRef.current) {
        glowRef.current.style.transform = `translate3d(${currentGlow.x}px, ${currentGlow.y}px, 0)`;
      }

      trailPositionsRef.current.forEach((trail, index) => {
        const targetX = nextX - index * 8;
        const targetY = nextY - index * 8;
        const dot = trailRefs.current[index];
        if (!dot) return;

        trail.x += (targetX - trail.x) * (0.22 + index * 0.06);
        trail.y += (targetY - trail.y) * (0.22 + index * 0.06);

        const opacity = 0.35 - index * 0.07;
        const size = 6 - index * 1.2;
        dot.style.transform = `translate(${trail.x}px, ${trail.y}px)`;
        dot.style.width = `${size}px`;
        dot.style.height = `${size}px`;
        dot.style.opacity = String(Math.max(0.04, opacity));
      });

      animationRef.current = requestAnimationFrame(updateCursor);
    };

    animationRef.current = requestAnimationFrame(updateCursor);

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [positionRef, shouldRender]);

  if (!shouldRender) return null;

  return (
    <div className="pointer-events-none fixed inset-0 z-0 overflow-hidden" aria-hidden="true">
      <div
        ref={glowRef}
        className="cursor-glow"
        style={{
          left: 0,
          top: 0,
          width: 620,
          height: 620,
          transform: 'translate3d(0, 0, 0)',
        }}
      />

      {Array.from({ length: TRAIL_COUNT }).map((_, index) => (
        <motion.span
          key={index}
          ref={(node) => {
            trailRefs.current[index] = node;
          }}
          className="cursor-trail-dot"
          style={{
            left: 0,
            top: 0,
            width: 6 - index * 1.2,
            height: 6 - index * 1.2,
            opacity: 0.35 - index * 0.07,
            transform: 'translate(0px, 0px)',
          }}
        />
      ))}
    </div>
  );
}
