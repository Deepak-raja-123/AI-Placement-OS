'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { AlertCircle, Bell, CheckCircle, CheckCircle2, Loader2, Trash2 } from 'lucide-react';
import {
  deleteNotification,
  getNotifications,
  markAllNotificationsRead,
  markNotificationRead,
  Notification,
} from '@/services/notifications';
import { isAuthenticated } from '@/services/auth';

export default function NotificationsPage() {
  const router = useRouter();
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [markingAll, setMarkingAll] = useState(false);

  const load = useCallback(async () => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    setLoading(true);
    setError(null);
    try {
      const res = await getNotifications();
      setNotifications(res.notifications);
      setUnreadCount(res.unread_count);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to load notifications.';
      if (msg.includes('401')) { router.push('/login'); return; }
      setError(msg);
    } finally {
      setLoading(false);
    }
  }, [router]);

  useEffect(() => { load(); }, [load]);

  const handleMarkRead = async (id: string) => {
    try {
      const updated = await markNotificationRead(id);
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: updated.is_read } : n))
      );
      setUnreadCount((c) => Math.max(0, c - 1));
    } catch {
      // Non-critical — don't surface toast for individual mark-read failure
    }
  };

  const handleMarkAllRead = async () => {
    setMarkingAll(true);
    try {
      await markAllNotificationsRead();
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      setUnreadCount(0);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to mark all as read.');
    } finally {
      setMarkingAll(false);
    }
  };

  const handleDelete = async (id: string) => {
    const wasUnread = notifications.find((n) => n.id === id)?.is_read === false;
    try {
      await deleteNotification(id);
      setNotifications((prev) => prev.filter((n) => n.id !== id));
      if (wasUnread) setUnreadCount((c) => Math.max(0, c - 1));
    } catch {
      // Non-critical
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="p-6 space-y-6 max-w-2xl mx-auto w-full">

          {/* Header */}
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div>
              <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                <Bell className="w-6 h-6 text-indigo-400" />
                Notifications
                {unreadCount > 0 && (
                  <span className="ml-1 rounded-full bg-indigo-500 px-2 py-0.5 text-xs font-bold text-white">
                    {unreadCount}
                  </span>
                )}
              </h2>
              <p className="text-sm text-slate-400 mt-1">
                Your activity alerts and system messages.
              </p>
            </div>

            {unreadCount > 0 && (
              <button
                onClick={handleMarkAllRead}
                disabled={markingAll}
                className="flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-800/50 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-indigo-400/40 hover:text-indigo-300 disabled:opacity-50"
              >
                {markingAll ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <CheckCircle2 className="w-3.5 h-3.5" />
                )}
                Mark all as read
              </button>
            )}
          </div>

          {/* Loading */}
          {loading && (
            <div className="flex items-center gap-3 text-slate-400">
              <Loader2 className="w-5 h-5 animate-spin text-indigo-500" />
              <span className="text-sm">Loading notifications...</span>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="flex items-start gap-2 px-4 py-3 rounded-xl border border-red-500/30 bg-red-500/10 text-sm text-red-400">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              {error}
            </div>
          )}

          {/* Empty state */}
          {!loading && !error && notifications.length === 0 && (
            <div className="glass-card p-10 rounded-2xl border border-slate-800 text-center">
              <Bell className="w-10 h-10 text-slate-600 mx-auto mb-3" />
              <p className="text-slate-400 text-sm">No notifications yet.</p>
            </div>
          )}

          {/* Notification list */}
          <div className="space-y-3">
            {notifications.map((n) => (
              <div
                key={n.id}
                className={`glass-card p-4 rounded-2xl border flex items-start gap-4 transition-opacity ${
                  n.is_read ? 'border-slate-800 opacity-70' : 'border-indigo-500/30 bg-indigo-950/10'
                }`}
              >
                {/* Icon */}
                <button
                  onClick={() => !n.is_read && handleMarkRead(n.id)}
                  disabled={n.is_read}
                  aria-label={n.is_read ? 'Already read' : 'Mark as read'}
                  className={`w-9 h-9 rounded-full flex items-center justify-center shrink-0 transition ${
                    n.is_read
                      ? 'bg-slate-800 cursor-default'
                      : 'bg-indigo-500/20 hover:bg-indigo-500/30 cursor-pointer'
                  }`}
                >
                  {n.is_read
                    ? <CheckCircle className="w-4 h-4 text-slate-500" />
                    : <Bell className="w-4 h-4 text-indigo-400" />}
                </button>

                {/* Content */}
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-semibold text-slate-200">{n.title}</p>
                  <p className="text-xs text-slate-400 mt-0.5">{n.message}</p>
                  {n.created_at && (
                    <p className="text-[10px] text-slate-600 mt-1">
                      {new Date(n.created_at).toLocaleString()}
                    </p>
                  )}
                </div>

                {/* Unread dot + delete */}
                <div className="flex flex-col items-center gap-2 shrink-0">
                  {!n.is_read && (
                    <span className="w-2 h-2 rounded-full bg-indigo-500" />
                  )}
                  <button
                    onClick={() => handleDelete(n.id)}
                    aria-label="Delete notification"
                    className="text-slate-600 hover:text-rose-400 transition"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </main>
      </div>
    </div>
  );
}
