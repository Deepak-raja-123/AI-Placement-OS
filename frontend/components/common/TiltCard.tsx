'use client';

import { motion, useMotionValue, useReducedMotion, useSpring, useTransform } from 'framer-motion';
import type { ReactNode } from 'react';

interface TiltCardProps {
  children: ReactNode;
  className?: string;
  disabled?: boolean;
}

export function TiltCard({ children, className = '', disabled = false }: TiltCardProps) {
  const reducedMotion = useReducedMotion();
  const rotateX = useMotionValue(0);
  const rotateY = useMotionValue(0);

  const springX = useSpring(rotateX, { stiffness: 320, damping: 28 });
  const springY = useSpring(rotateY, { stiffness: 320, damping: 28 });
  const transform = useTransform(
    [springX, springY],
    ([x, y]) => `perspective(1000px) rotateX(${x}deg) rotateY(${y}deg)`
  );

  const handlePointerMove = (event: React.PointerEvent<HTMLDivElement>) => {
    if (disabled || reducedMotion) return;

    const rect = event.currentTarget.getBoundingClientRect();
    const px = (event.clientX - rect.left) / rect.width;
    const py = (event.clientY - rect.top) / rect.height;

    const nextRotateY = (px - 0.5) * 4;
    const nextRotateX = (0.5 - py) * 4;

    rotateY.set(Math.max(-2, Math.min(2, nextRotateY)));
    rotateX.set(Math.max(-2, Math.min(2, nextRotateX)));
  };

  const handlePointerLeave = () => {
    rotateX.set(0);
    rotateY.set(0);
  };

  if (disabled || reducedMotion) {
    return <div className={className}>{children}</div>;
  }

  return (
    <motion.div
      className={className}
      style={{ transform }}
      onPointerMove={handlePointerMove}
      onPointerLeave={handlePointerLeave}
    >
      {children}
    </motion.div>
  );
}
