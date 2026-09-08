'use client';

/**
 * EditProfileModal — inline modal for editing the user's display name.
 *
 * Design: matches the existing Placement OS dark/glass UI.
 * Calls PATCH /api/v1/users/me, then updates the Zustand auth store so
 * the Navbar avatar and name update immediately without a page reload.
 */

import React, { useEffect, useRef, useState } from 'react';
import { Loader2, User, X } from 'lucide-react';
import toast from 'react-hot-toast';
import { cn } from '@/lib/utils';
import { updateMe } from '@/services/user';
import { useStore } from '@/store/authStore';

interface EditProfileModalProps {
  onClose: () => void;
}

export function EditProfileModal({ onClose }: EditProfileModalProps) {
  const { user, updateUser } = useStore();
  const [name, setName] = useState(user?.fullName ?? '');
  const [saving, setSaving] = useState(false);
  const [fieldError, setFieldError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Focus input on open
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  // Close on Escape
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [onClose]);

  const validate = (): boolean => {
    const trimmed = name.trim();
    if (trimmed.length < 2) {
      setFieldError('Name must be at least 2 characters.');
      return false;
    }
    if (trimmed.length > 100) {
      setFieldError('Name must be 100 characters or fewer.');
      return false;
    }
    setFieldError(null);
    return true;
  };

  const handleSave = async () => {
    if (!validate()) return;
    setSaving(true);
    try {
      const updated = await updateMe({ full_name: name.trim() });
      // Sync Zustand store — Navbar updates immediately
      updateUser({ fullName: updated.full_name });
      toast.success('Profile updated.');
      onClose();
    } catch (err) {
      const msg =
        err instanceof Error ? err.message : 'Failed to save profile.';
      toast.error(msg);
      // Keep form open with user's values intact on failure
    } finally {
      setSaving(false);
    }
  };

  return (
    /* Backdrop */
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm"
      onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}
      role="dialog"
      aria-modal="true"
      aria-label="Edit Profile"
    >
      {/* Modal panel */}
      <div className="w-full max-w-md rounded-2xl border border-slate-700/60 bg-slate-900/95 p-6 shadow-xl backdrop-blur-sm">

        {/* Header */}
        <div className="mb-5 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-500/15">
              <User className="h-4 w-4 text-indigo-400" />
            </div>
            <h2 className="text-base font-semibold text-white">Edit Profile</h2>
          </div>
          <button
            onClick={onClose}
            aria-label="Close"
            className="rounded-lg p-1 text-slate-400 transition hover:bg-slate-800 hover:text-slate-200"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Form */}
        <div className="space-y-4">
          {/* Display Name */}
          <div>
            <label
              htmlFor="edit-full-name"
              className="mb-1.5 block text-xs font-medium text-slate-400"
            >
              Display Name
            </label>
            <input
              ref={inputRef}
              id="edit-full-name"
              type="text"
              value={name}
              onChange={(e) => {
                setName(e.target.value);
                setFieldError(null);
              }}
              onKeyDown={(e) => { if (e.key === 'Enter') handleSave(); }}
              maxLength={100}
              className={cn(
                'w-full rounded-xl border bg-slate-800/60 px-4 py-2.5 text-sm text-slate-100',
                'placeholder-slate-500 transition',
                'focus:outline-none focus:ring-2 focus:ring-indigo-500/50',
                fieldError
                  ? 'border-rose-500/60 focus:ring-rose-500/40'
                  : 'border-slate-700/60 focus:border-indigo-500/50',
              )}
              placeholder="Your name"
            />
            {fieldError && (
              <p className="mt-1.5 text-xs text-rose-400">{fieldError}</p>
            )}
          </div>

          {/* Email — read-only */}
          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-400">
              Email
            </label>
            <input
              type="email"
              value={user?.email ?? ''}
              readOnly
              className="w-full cursor-not-allowed rounded-xl border border-slate-700/40 bg-slate-800/30 px-4 py-2.5 text-sm text-slate-500"
            />
            <p className="mt-1 text-[10px] text-slate-600">
              Email cannot be changed here.
            </p>
          </div>
        </div>

        {/* Actions */}
        <div className="mt-6 flex justify-end gap-3">
          <button
            onClick={onClose}
            disabled={saving}
            className="rounded-xl border border-slate-700 bg-slate-800/50 px-4 py-2 text-sm font-medium text-slate-300 transition hover:border-slate-600 hover:text-white disabled:opacity-50"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className={cn(
              'flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold text-white transition',
              'bg-indigo-600 hover:bg-indigo-500 active:scale-95',
              'focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400',
              saving && 'cursor-not-allowed opacity-60',
            )}
          >
            {saving && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
            {saving ? 'Saving…' : 'Save Changes'}
          </button>
        </div>
      </div>
    </div>
  );
}
