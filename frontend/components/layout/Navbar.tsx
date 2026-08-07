'use client';

import React from 'react';
import { Flame, Coins, Zap, Bell, Search, User } from 'lucide-react';
import { useStore } from '@/store/authStore';

export const Navbar = () => {
  const { user, streakDays, xp, coins } = useStore();

  return (
    <header className="sticky top-0 z-30 h-16 w-full glass-panel border-b border-slate-800/80 px-6 flex items-center justify-between">
      {/* Search Bar */}
      <div className="relative w-72">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
        <input
          type="text"
          placeholder="Ask AI or search topics, companies..."
          className="w-full bg-slate-900/80 border border-slate-800 rounded-lg pl-9 pr-4 py-1.5 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
        />
      </div>

      {/* Stats & User Info */}
      <div className="flex items-center gap-5">
        {/* Streak */}
        <div className="flex items-center gap-1.5 bg-amber-500/10 border border-amber-500/20 px-3 py-1 rounded-full text-amber-400 text-xs font-semibold">
          <Flame className="w-4 h-4 fill-amber-500" />
          <span>{streakDays} Days</span>
        </div>

        {/* XP */}
        <div className="flex items-center gap-1.5 bg-indigo-500/10 border border-indigo-500/20 px-3 py-1 rounded-full text-indigo-400 text-xs font-semibold">
          <Zap className="w-4 h-4 fill-indigo-500" />
          <span>{xp} XP</span>
        </div>

        {/* Coins */}
        <div className="flex items-center gap-1.5 bg-yellow-500/10 border border-yellow-500/20 px-3 py-1 rounded-full text-yellow-400 text-xs font-semibold">
          <Coins className="w-4 h-4 fill-yellow-500" />
          <span>{coins}</span>
        </div>

        <button className="relative p-2 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-800/50 transition">
          <Bell className="w-5 h-5" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-indigo-500 rounded-full animate-ping" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-indigo-500 rounded-full" />
        </button>

        {/* User Badge */}
        <div className="flex items-center gap-3 pl-3 border-l border-slate-800">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center text-white font-bold text-sm shadow-md">
            {user?.fullName.charAt(0) || 'U'}
          </div>
          <div className="hidden sm:block text-left">
            <p className="text-xs font-semibold text-slate-200">{user?.fullName}</p>
            <p className="text-[10px] text-slate-400">{user?.currentYear}</p>
          </div>
        </div>
      </div>
    </header>
  );
};