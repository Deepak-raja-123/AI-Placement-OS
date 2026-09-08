'use client';

/**
 * ThemeProvider — Light / Dark / System theme support.
 *
 * Implemented with plain React context + localStorage so no extra packages
 * are needed.  The resolved class ('dark' or 'light') is applied to
 * <html> immediately and persisted in localStorage under 'theme'.
 *
 * Usage
 * -----
 *   wrap <body> children with <ThemeProvider>
 *   consume with useTheme()
 */

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from 'react';

export type ThemeChoice = 'dark' | 'light' | 'system';

interface ThemeContextValue {
  theme: ThemeChoice;
  setTheme: (t: ThemeChoice) => void;
  /** The actually-applied class: 'dark' or 'light' */
  resolved: 'dark' | 'light';
}

const ThemeContext = createContext<ThemeContextValue>({
  theme: 'dark',
  setTheme: () => {},
  resolved: 'dark',
});

export function useTheme() {
  return useContext(ThemeContext);
}

const STORAGE_KEY = 'theme';

function getSystemPreference(): 'dark' | 'light' {
  if (typeof window === 'undefined') return 'dark';
  return window.matchMedia('(prefers-color-scheme: dark)').matches
    ? 'dark'
    : 'light';
}

function resolveTheme(choice: ThemeChoice): 'dark' | 'light' {
  return choice === 'system' ? getSystemPreference() : choice;
}

function applyTheme(resolved: 'dark' | 'light') {
  const html = document.documentElement;
  if (resolved === 'dark') {
    html.classList.add('dark');
    html.classList.remove('light');
  } else {
    html.classList.add('light');
    html.classList.remove('dark');
  }
}

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setThemeState] = useState<ThemeChoice>('dark');
  const [resolved, setResolved] = useState<'dark' | 'light'>('dark');

  // Initialise from localStorage on mount (client-only)
  useEffect(() => {
    const stored = (localStorage.getItem(STORAGE_KEY) as ThemeChoice | null) ?? 'dark';
    const r = resolveTheme(stored);
    setThemeState(stored);
    setResolved(r);
    applyTheme(r);
  }, []);

  // Listen to OS preference changes when theme === 'system'
  useEffect(() => {
    if (theme !== 'system') return;
    const mq = window.matchMedia('(prefers-color-scheme: dark)');
    const handler = () => {
      const r = getSystemPreference();
      setResolved(r);
      applyTheme(r);
    };
    mq.addEventListener('change', handler);
    return () => mq.removeEventListener('change', handler);
  }, [theme]);

  const setTheme = useCallback((t: ThemeChoice) => {
    localStorage.setItem(STORAGE_KEY, t);
    const r = resolveTheme(t);
    setThemeState(t);
    setResolved(r);
    applyTheme(r);
  }, []);

  return (
    <ThemeContext.Provider value={{ theme, setTheme, resolved }}>
      {children}
    </ThemeContext.Provider>
  );
}
