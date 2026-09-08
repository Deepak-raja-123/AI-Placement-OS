import type { Metadata } from 'next';
import './globals.css';
import { CursorEffects } from '@/components/common/CursorEffects';
import { ThemeProvider } from '@/components/common/ThemeProvider';
import { Toaster } from 'react-hot-toast';

export const metadata: Metadata = {
  title: 'AI Placement OS - Your Personal AI Career Coach',
  description: 'AI-powered campus placement and career coach platform',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    /*
     * We intentionally omit className="dark" here.
     * ThemeProvider reads localStorage on mount and immediately adds either
     * "dark" or "light" to <html>.  The inline script below prevents a flash
     * by applying the stored class synchronously before React hydrates.
     */
    <html lang="en" suppressHydrationWarning>
      <head>
        {/* Blocking inline script — runs before paint to prevent theme flash */}
        <script
          dangerouslySetInnerHTML={{
            __html: `
(function(){
  try {
    var t = localStorage.getItem('theme') || 'dark';
    var r = t === 'system'
      ? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
      : t;
    document.documentElement.classList.add(r);
  } catch(e) {
    document.documentElement.classList.add('dark');
  }
})();
            `.trim(),
          }}
        />
      </head>
      <body className="bg-slate-950 text-slate-100 antialiased selection:bg-indigo-500 selection:text-white">
        <ThemeProvider>
          <CursorEffects />
          {children}
          <Toaster
            position="bottom-right"
            toastOptions={{
              style: {
                background: '#1e293b',
                color: '#f1f5f9',
                border: '1px solid rgba(99,102,241,0.25)',
                borderRadius: '12px',
                fontSize: '14px',
              },
              success: {
                iconTheme: { primary: '#818cf8', secondary: '#1e293b' },
              },
              error: {
                iconTheme: { primary: '#f87171', secondary: '#1e293b' },
              },
            }}
          />
        </ThemeProvider>
      </body>
    </html>
  );
}
