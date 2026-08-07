'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { 
  LayoutDashboard, 
  Map, 
  Bot, 
  Code2, 
  BrainCircuit, 
  Mic, 
  FileText, 
  Building2, 
  Briefcase, 
  Users, 
  BarChart3, 
  Settings 
} from 'lucide-react';
import { cn } from '@/lib/utils';

const navItems = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { name: 'AI Roadmap', href: '/roadmap', icon: Map },
  { name: 'AI Mentor', href: '/mentor', icon: Bot },
  { name: 'Coding Practice', href: '#', icon: Code2, badge: 'Soon' },
  { name: 'Aptitude Prep', href: '#', icon: BrainCircuit, badge: 'Soon' },
  { name: 'Communication', href: '#', icon: Mic, badge: 'Soon' },
  { name: 'Resume Intelligence', href: '#', icon: FileText, badge: 'Soon' },
  { name: 'Company Prep', href: '#', icon: Building2, badge: 'Soon' },
  { name: 'Jobs Portal', href: '#', icon: Briefcase, badge: 'Soon' },
  { name: 'Analytics', href: '#', icon: BarChart3, badge: 'Soon' },
];

export const Sidebar = () => {
  const pathname = usePathname();

  return (
    <aside className="w-64 glass-panel border-r border-slate-800/80 h-screen sticky top-0 flex flex-col justify-between p-4 z-40">
      <div>
        {/* Brand Logo */}
        <div className="flex items-center gap-3 px-3 py-4 mb-4">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-500 via-purple-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <Bot className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-lg leading-none tracking-tight gradient-text">Placement OS</h1>
            <span className="text-[10px] text-indigo-400 font-medium tracking-widest uppercase">Personal AI Coach</span>
          </div>
        </div>

        {/* Navigation Menu */}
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
                {item.badge && (
                  <span className="text-[10px] bg-slate-800 border border-slate-700 text-slate-400 px-1.5 py-0.5 rounded">
                    {item.badge}
                  </span>
                )}
              </Link>
            );
          })}
        </nav>
      </div>

      {/* Footer Profile Quick Settings */}
      <div className="pt-4 border-t border-slate-800/80">
        <button className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-slate-400 hover:text-slate-200 hover:bg-slate-800/40 transition">
          <Settings className="w-4 h-4" />
          <span>System Settings</span>
        </button>
      </div>
    </aside>
  );
};