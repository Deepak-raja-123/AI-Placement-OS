'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import {
  Bell,
  Briefcase,
  Globe,
  Lock,
  MessageSquare,
  Monitor,
  Moon,
  Settings,
  Shield,
  Sun,
  User,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { getSettings, updateSettings, UserSettings } from '@/services/settings';
import { isAuthenticated } from '@/services/auth';
import { useTheme, ThemeChoice } from '@/components/common/ThemeProvider';
import { EditProfileModal } from '@/components/settings/EditProfileModal';

// ─── Shell ────────────────────────────────────────────────────────────────────
function Shell({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <Navbar />
        {children}
      </div>
    </div>
  );
}

// ─── Toggle switch ────────────────────────────────────────────────────────────
interface ToggleProps {
  value: boolean;
  onChange: (v: boolean) => void;
  disabled?: boolean;
  ariaLabel?: string;
}

function Toggle({ value, onChange, disabled = false, ariaLabel }: ToggleProps) {
  return (
    <button
      role="switch"
      aria-checked={value}
      aria-label={ariaLabel}
      disabled={disabled}
      onClick={() => onChange(!value)}
      className={cn(
        'relative inline-flex h-5 w-9 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent',
        'transition-colors duration-200 ease-in-out',
        'focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 focus-visible:ring-offset-1 focus-visible:ring-offset-slate-950',
        value ? 'bg-indigo-500' : 'bg-slate-700',
        disabled && 'opacity-50 cursor-not-allowed',
      )}
    >
      <span
        className={cn(
          'pointer-events-none inline-block h-4 w-4 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out',
          value ? 'translate-x-4' : 'translate-x-0',
        )}
      />
    </button>
  );
}

// ─── SettingRow ───────────────────────────────────────────────────────────────
function SettingRow({
  icon,
  title,
  description,
  children,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="flex items-start justify-between gap-4 py-4">
      <div className="flex items-start gap-3">
        <div className="mt-0.5 flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-slate-800 text-slate-400">
          {icon}
        </div>
        <div>
          <p className="text-sm font-medium text-slate-200">{title}</p>
          <p className="mt-0.5 text-xs text-slate-500">{description}</p>
        </div>
      </div>
      {children && <div className="flex-shrink-0">{children}</div>}
    </div>
  );
}

// ─── SectionCard ─────────────────────────────────────────────────────────────
function SectionCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="rounded-2xl border border-slate-700/60 bg-slate-900/60 backdrop-blur-sm">
      <div className="border-b border-slate-800/70 px-5 py-3.5">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</h2>
      </div>
      <div className="divide-y divide-slate-800/50 px-5">{children}</div>
    </div>
  );
}

// ─── Theme option button ──────────────────────────────────────────────────────
function ThemeOption({
  value,
  current,
  icon,
  label,
  onSelect,
}: {
  value: ThemeChoice;
  current: ThemeChoice;
  icon: React.ReactNode;
  label: string;
  onSelect: (v: ThemeChoice) => void;
}) {
  const active = value === current;
  return (
    <button
      onClick={() => onSelect(value)}
      aria-pressed={active}
      className={cn(
        'flex flex-1 flex-col items-center gap-1.5 rounded-xl border px-3 py-3 text-xs font-medium transition-all duration-150',
        'focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400',
        active
          ? 'border-indigo-500/60 bg-indigo-500/10 text-indigo-200'
          : 'border-slate-700/50 bg-slate-800/30 text-slate-400 hover:border-slate-600 hover:text-slate-300',
      )}
    >
      {icon}
      {label}
    </button>
  );
}

// ─── Main page ────────────────────────────────────────────────────────────────
export default function SettingsPage() {
  const router = useRouter();
  const { theme, setTheme } = useTheme();

  const [settings, setSettings] = useState<UserSettings | null>(null);
  const [loading, setLoading] = useState(true);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [saving, setSaving] = useState<string | null>(null);
  const [showEditProfile, setShowEditProfile] = useState(false);

  // ── Load settings on mount ────────────────────────────────────────────────
  const load = useCallback(async () => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    try {
      const data = await getSettings();
      setSettings(data);
      // Restore server-persisted theme (only if different from localStorage)
      if (data.theme && data.theme !== theme) {
        setTheme(data.theme as ThemeChoice);
      }
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to load settings.';
      if (msg.includes('401')) { router.push('/login'); return; }
    } finally {
      setLoading(false);
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [router]);

  useEffect(() => { load(); }, [load]);

  // ── Toggle handler ────────────────────────────────────────────────────────
  const handleToggle = async (
    field: keyof Omit<UserSettings, 'user_id' | 'updated_at' | 'theme'>,
    value: boolean,
  ) => {
    if (!settings) return;
    const previous = settings[field] as boolean;
    setSettings((prev) => prev ? { ...prev, [field]: value } : prev);
    setSaveError(null);
    setSaving(field);
    try {
      const updated = await updateSettings({ [field]: value });
      setSettings(updated);
    } catch (err) {
      setSettings((prev) => prev ? { ...prev, [field]: previous } : prev);
      setSaveError(err instanceof Error ? err.message : 'Failed to save setting.');
    } finally {
      setSaving(null);
    }
  };

  // ── Theme handler — apply immediately, persist to DB ─────────────────────
  const handleTheme = async (t: ThemeChoice) => {
    setTheme(t); // immediate visual change
    try {
      const updated = await updateSettings({ theme: t });
      setSettings(updated);
    } catch {
      // Theme is already applied locally; server failure is non-critical
    }
  };

  if (loading) {
    return (
      <Shell>
        <main className="flex flex-1 items-center justify-center">
          <div className="h-6 w-6 animate-spin rounded-full border-2 border-slate-700 border-t-indigo-400" />
        </main>
      </Shell>
    );
  }

  return (
    <>
      {showEditProfile && (
        <EditProfileModal onClose={() => setShowEditProfile(false)} />
      )}

      <Shell>
        <main className="flex-1 overflow-y-auto px-4 py-6 sm:px-6 lg:px-8">
          <div className="mx-auto w-full max-w-2xl space-y-6">

            {/* Header */}
            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-500/15">
                <Settings className="h-5 w-5 text-indigo-400" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">System Settings</h1>
                <p className="text-xs text-slate-500">Manage your account and preferences</p>
              </div>
            </div>

            {/* Error banner */}
            {saveError && (
              <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 px-4 py-3 text-sm text-rose-400">
                {saveError}
              </div>
            )}

            {/* ── Account ── */}
            <SectionCard title="Account">
              <SettingRow
                icon={<User className="h-4 w-4" />}
                title="Profile"
                description="Update your display name and account information"
              >
                <button
                  onClick={() => setShowEditProfile(true)}
                  className="rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-indigo-400/50 hover:text-indigo-300"
                >
                  Edit Profile
                </button>
              </SettingRow>
              <SettingRow
                icon={<Lock className="h-4 w-4" />}
                title="Password & Security"
                description="Change your password and enable two-factor authentication"
              >
                <span className="rounded-full bg-amber-500/10 px-2 py-0.5 text-[10px] font-semibold text-amber-400">
                  Coming soon
                </span>
              </SettingRow>
            </SectionCard>

            {/* ── Notifications ── */}
            <SectionCard title="Notifications">
              <SettingRow
                icon={<Bell className="h-4 w-4" />}
                title="Email Notifications"
                description="Receive activity summaries and alerts via email"
              >
                <Toggle
                  value={settings?.email_notifications ?? true}
                  onChange={(v) => handleToggle('email_notifications', v)}
                  disabled={saving === 'email_notifications'}
                  ariaLabel="Toggle email notifications"
                />
              </SettingRow>
              <SettingRow
                icon={<MessageSquare className="h-4 w-4" />}
                title="Interview Reminders"
                description="Get reminders before scheduled mock interviews"
              >
                <Toggle
                  value={settings?.interview_reminders ?? true}
                  onChange={(v) => handleToggle('interview_reminders', v)}
                  disabled={saving === 'interview_reminders'}
                  ariaLabel="Toggle interview reminders"
                />
              </SettingRow>
              <SettingRow
                icon={<Briefcase className="h-4 w-4" />}
                title="Job Alerts"
                description="Notifications for new job postings matching your profile"
              >
                <Toggle
                  value={settings?.job_alerts ?? true}
                  onChange={(v) => handleToggle('job_alerts', v)}
                  disabled={saving === 'job_alerts'}
                  ariaLabel="Toggle job alerts"
                />
              </SettingRow>
              <SettingRow
                icon={<Bell className="h-4 w-4" />}
                title="Daily Study Reminders"
                description="Daily nudges to keep your placement preparation on track"
              >
                <Toggle
                  value={settings?.study_reminders ?? true}
                  onChange={(v) => handleToggle('study_reminders', v)}
                  disabled={saving === 'study_reminders'}
                  ariaLabel="Toggle daily study reminders"
                />
              </SettingRow>
              <SettingRow
                icon={<Bell className="h-4 w-4" />}
                title="Push Notifications"
                description="View and manage all your in-app notifications"
              >
                <button
                  onClick={() => router.push('/notifications')}
                  className="rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-indigo-400/50 hover:text-indigo-300"
                >
                  View Notifications
                </button>
              </SettingRow>
            </SectionCard>

            {/* ── Appearance ── */}
            <SectionCard title="Appearance">
              <div className="py-4 space-y-3">
                <div className="flex items-start gap-3">
                  <div className="mt-0.5 flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-slate-800 text-slate-400">
                    <Moon className="h-4 w-4" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-slate-200">Theme</p>
                    <p className="mt-0.5 text-xs text-slate-500">
                      Choose how Placement OS looks to you
                    </p>
                  </div>
                </div>

                {/* Theme selector buttons */}
                <div className="flex gap-2 pt-1">
                  <ThemeOption
                    value="light"
                    current={theme}
                    onSelect={handleTheme}
                    icon={<Sun className="h-4 w-4" />}
                    label="Light"
                  />
                  <ThemeOption
                    value="dark"
                    current={theme}
                    onSelect={handleTheme}
                    icon={<Moon className="h-4 w-4" />}
                    label="Dark"
                  />
                  <ThemeOption
                    value="system"
                    current={theme}
                    onSelect={handleTheme}
                    icon={<Monitor className="h-4 w-4" />}
                    label="System"
                  />
                </div>
              </div>
            </SectionCard>

            {/* ── Privacy ── */}
            <SectionCard title="Privacy">
              <SettingRow
                icon={<Shield className="h-4 w-4" />}
                title="Data & Privacy"
                description="Manage how your data is used on this platform"
              >
                <span className="rounded-full bg-amber-500/10 px-2 py-0.5 text-[10px] font-semibold text-amber-400">
                  Coming soon
                </span>
              </SettingRow>
              <SettingRow
                icon={<Globe className="h-4 w-4" />}
                title="Community Visibility"
                description="Control who can see your activity in the community"
              >
                <Toggle
                  value={settings?.community_visibility ?? true}
                  onChange={(v) => handleToggle('community_visibility', v)}
                  disabled={saving === 'community_visibility'}
                  ariaLabel="Toggle community visibility"
                />
              </SettingRow>
            </SectionCard>

            <p className="text-center text-xs text-slate-700">
              AI Placement OS · Settings are saved automatically
            </p>
          </div>
        </main>
      </Shell>
    </>
  );
}
