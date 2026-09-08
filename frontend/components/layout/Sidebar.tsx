'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  LayoutDashboard, Map, Bot, Code2, BrainCircuit, Mic, Gamepad2,
  FileText, Building2, Briefcase, Users, BarChart3, Settings,
  MessageSquare, Bell, Bookmark, LineChart
} from 'lucide-react';
import { cn } from '@/lib/utils';

const navItems = [
  { name: 'Dashboard',          href: '/dashboard',      icon: LayoutDashboard },
  { name: 'AI Roadmap',         href: '/roadmap',         icon: Map },
  { name: 'AI Mentor',          href: '/mentor',          icon: Bot },
  { name: 'Coding Practice',    href: '/coding',          icon: Code2 },
  { name: 'Games',              href: '/games',            icon: Gamepad2 },
  { name: 'Aptitude Prep',      href: '/aptitude',        icon: BrainCircuit },
  { name: 'Communication',      href: '/communication',   icon: Mic },
  { name: 'Mock Interview',     href: '/interview',       icon: MessageSquare },
  { name: 'Resume Intelligence',href: '/resume',          icon: FileText },
  { name: 'Company Prep',       href: '/company',         icon: Building2 },
  { name: 'Jobs Portal',        href: '/jobs',            icon: Briefcase },
  { name: 'Saved Jobs',         href: '/saved-jobs',      icon: Bookmark },
  { name: 'Analytics',          href: '/analytics',       icon: BarChart3 },
  { name: 'Job Market',         href: '/job-market',       icon: LineChart },
  { name: 'Notifications',      href: '/notifications',   icon: Bell },
  { name: 'Community',          href: '/community',       icon: Users },
];

export const Sidebar = () => {
  const pathname = usePathname();

  return (
    <aside className="w-64 glass-panel border-r border-slate-800/80 h-screen sticky top-0 flex flex-col justify-between p-4 z-40 overflow-y-auto">
      <div>
        {/* Brand */}
        <div className="flex items-center gap-3 px-3 py-4 mb-4">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-500 via-purple-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <Bot className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-lg leading-none tracking-tight gradient-text">Placement OS</h1>
            <span className="text-[10px] text-indigo-400 font-medium tracking-widest uppercase">Personal AI Coach</span>
          </div>
        </div>

        {/* Navigation */}
        <nav className="space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.name}
                href={item.href}
                className={cn(
                  'flex items-center justify-between px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200',
                  isActive
                    ? 'bg-gradient-to-r from-indigo-600/30 to-purple-600/20 text-white border border-indigo-500/30 shadow-md shadow-indigo-950'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
                )}
              >
                <div className="flex items-center gap-3">
                  <Icon className={cn('w-4 h-4', isActive ? 'text-indigo-400' : 'text-slate-400')} />
                  <span>{item.name}</span>
                </div>
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="pt-4 border-t border-slate-800/80">
        <Link
          href="/settings"
          className={cn(
            'flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200',
            pathname === '/settings'
              ? 'bg-gradient-to-r from-indigo-600/30 to-purple-600/20 text-white border border-indigo-500/30 shadow-md shadow-indigo-950'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
          )}
        >
          <Settings className={cn('w-4 h-4', pathname === '/settings' ? 'text-indigo-400' : 'text-slate-400')} />
          <span>System Settings</span>
        </Link>
      </div>
    </aside>
  );
};
