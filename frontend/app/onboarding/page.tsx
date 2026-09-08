'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Bot, ChevronRight, GraduationCap, Target, Code, Sparkles, Loader2 } from 'lucide-react';
import { createProfile, getProfile, updateProfile } from '@/services/profile';
import { isAuthenticated } from '@/services/auth';

type SkillLevel = 'Beginner' | 'Intermediate' | 'Advanced';
type AcademicYear = 'First Year' | 'Second Year' | 'Third Year' | 'Final Year';

export default function OnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Step 1: Academic
  const [college, setCollege] = useState('');
  const [degree, setDegree] = useState('');
  const [department, setDepartment] = useState('');
  const [currentYear, setCurrentYear] = useState<AcademicYear>('Third Year');
  const [cgpa, setCgpa] = useState('8.0');
  const [backlogs, setBacklogs] = useState('0');

  // Step 2: Goals
  const [dreamCompany, setDreamCompany] = useState('');
  const [dreamPackage, setDreamPackage] = useState('');
  const [availableDailyHours, setAvailableDailyHours] = useState('4');
  const [githubUrl, setGithubUrl] = useState('');
  const [linkedinUrl, setLinkedinUrl] = useState('');

  // Step 3: Skills
  const [codingLevel, setCodingLevel] = useState<SkillLevel>('Intermediate');
  const [englishLevel, setEnglishLevel] = useState<SkillLevel>('Intermediate');
  const [aptitudeLevel, setAptitudeLevel] = useState<SkillLevel>('Intermediate');

  const handleSubmit = async () => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    setLoading(true);
    setError('');

    const profileData = {
      college: college || 'Not specified',
      degree: degree || 'B.Tech',
      department: department || 'Computer Science',
      current_year: currentYear,
      cgpa: parseFloat(cgpa) || 0,
      backlogs: parseInt(backlogs) || 0,
      programming_languages: [],
      technologies: [],
      known_skills: [],
      dream_company: dreamCompany || 'Not specified',
      dream_package: dreamPackage || 'Not specified',
      available_daily_hours: parseInt(availableDailyHours) || 4,
      coding_level: codingLevel,
      english_level: englishLevel,
      aptitude_level: aptitudeLevel,
      github_url: githubUrl || null,
      linkedin_url: linkedinUrl || null,
      portfolio_url: null,
    };

    try {
      // Try to get existing profile to decide create vs update
      let existingProfile = null;
      try {
        existingProfile = await getProfile();
      } catch {
        // 404 means no profile — will create
      }

      if (existingProfile) {
        await updateProfile(profileData);
      } else {
        await createProfile(profileData);
      }

      router.push('/dashboard');
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to save profile.';
      if (msg.includes('401')) {
        router.push('/login');
        return;
      }
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const inputClass =
    'w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-indigo-500 transition';
  const selectClass = inputClass;

  return (
    <main className="min-h-screen bg-slate-950 flex flex-col items-center justify-center p-4">
      <div className="w-full max-w-2xl glass-panel p-8 rounded-2xl border border-slate-800/80 shadow-2xl relative">
        {/* Header */}
        <div className="flex items-center justify-between mb-8 pb-6 border-b border-slate-800">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center text-white">
              <Bot className="w-6 h-6" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">AI Profile Calibration</h2>
              <p className="text-xs text-slate-400">Step {step} of 3</p>
            </div>
          </div>
          <div className="flex gap-2">
            {[1, 2, 3].map((s) => (
              <div key={s} className={`w-8 h-2 rounded-full transition-all ${s <= step ? 'bg-indigo-500' : 'bg-slate-800'}`} />
            ))}
          </div>
        </div>

        {/* Error */}
        {error && (
          <div className="mb-4 px-4 py-3 rounded-xl border border-red-500/30 bg-red-500/10 text-sm text-red-400">
            {error}
          </div>
        )}

        {/* Step 1 */}
        {step === 1 && (
          <div className="space-y-4">
            <h3 className="text-slate-200 font-semibold flex items-center gap-2">
              <GraduationCap className="w-5 h-5 text-indigo-400" />
              Academic Background
            </h3>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">College / University</label>
                <input type="text" value={college} onChange={(e) => setCollege(e.target.value)}
                  placeholder="e.g. IIT Bombay" className={inputClass} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Current Academic Year</label>
                <select value={currentYear} onChange={(e) => setCurrentYear(e.target.value as AcademicYear)} className={selectClass}>
                  <option value="First Year">First Year</option>
                  <option value="Second Year">Second Year</option>
                  <option value="Third Year">Third Year</option>
                  <option value="Final Year">Final Year</option>
                </select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Degree</label>
                <input type="text" value={degree} onChange={(e) => setDegree(e.target.value)}
                  placeholder="e.g. B.Tech" className={inputClass} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Department</label>
                <input type="text" value={department} onChange={(e) => setDepartment(e.target.value)}
                  placeholder="e.g. Computer Science" className={inputClass} />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">CGPA</label>
                <input type="number" step="0.1" min="0" max="10" value={cgpa}
                  onChange={(e) => setCgpa(e.target.value)} className={inputClass} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Active Backlogs</label>
                <input type="number" min="0" value={backlogs}
                  onChange={(e) => setBacklogs(e.target.value)} className={inputClass} />
              </div>
            </div>
          </div>
        )}

        {/* Step 2 */}
        {step === 2 && (
          <div className="space-y-4">
            <h3 className="text-slate-200 font-semibold flex items-center gap-2">
              <Target className="w-5 h-5 text-indigo-400" />
              Placement Aspirations
            </h3>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Dream Target Company</label>
                <input type="text" value={dreamCompany} onChange={(e) => setDreamCompany(e.target.value)}
                  placeholder="e.g. Zoho, Google, TCS" className={inputClass} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Target Package</label>
                <input type="text" value={dreamPackage} onChange={(e) => setDreamPackage(e.target.value)}
                  placeholder="e.g. 15 LPA" className={inputClass} />
              </div>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-400 mb-1">Daily Study Availability (Hours)</label>
              <input type="number" min="1" max="16" value={availableDailyHours}
                onChange={(e) => setAvailableDailyHours(e.target.value)} className={inputClass} />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">GitHub URL (optional)</label>
                <input type="url" value={githubUrl} onChange={(e) => setGithubUrl(e.target.value)}
                  placeholder="https://github.com/username" className={inputClass} />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">LinkedIn URL (optional)</label>
                <input type="url" value={linkedinUrl} onChange={(e) => setLinkedinUrl(e.target.value)}
                  placeholder="https://linkedin.com/in/..." className={inputClass} />
              </div>
            </div>
          </div>
        )}

        {/* Step 3 */}
        {step === 3 && (
          <div className="space-y-4">
            <h3 className="text-slate-200 font-semibold flex items-center gap-2">
              <Code className="w-5 h-5 text-indigo-400" />
              Skills &amp; Assessment Level
            </h3>
            <div className="grid grid-cols-3 gap-3">
              {([
                { label: 'Coding Skill', value: codingLevel, setter: setCodingLevel },
                { label: 'English Comm.', value: englishLevel, setter: setEnglishLevel },
                { label: 'Aptitude', value: aptitudeLevel, setter: setAptitudeLevel },
              ] as const).map(({ label, value, setter }) => (
                <div key={label} className="bg-slate-900 p-3 rounded-xl border border-slate-800">
                  <span className="text-xs font-semibold text-slate-300 block mb-2">{label}</span>
                  <select
                    value={value}
                    onChange={(e) => setter(e.target.value as SkillLevel)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                  >
                    <option value="Beginner">Beginner</option>
                    <option value="Intermediate">Intermediate</option>
                    <option value="Advanced">Advanced</option>
                  </select>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Actions */}
        <div className="flex items-center justify-between mt-8 pt-4 border-t border-slate-800">
          {step > 1 ? (
            <button onClick={() => setStep(step - 1)}
              className="px-5 py-2.5 rounded-xl border border-slate-800 text-slate-300 text-sm font-semibold hover:bg-slate-800/40 transition">
              Back
            </button>
          ) : <div />}

          {step < 3 ? (
            <button onClick={() => setStep(step + 1)}
              className="px-6 py-2.5 rounded-xl gradient-button text-white text-sm font-semibold flex items-center gap-2">
              <span>Next Step</span>
              <ChevronRight className="w-4 h-4" />
            </button>
          ) : (
            <button onClick={handleSubmit} disabled={loading}
              className="px-6 py-2.5 rounded-xl gradient-button text-white text-sm font-semibold flex items-center gap-2 disabled:opacity-60 disabled:cursor-not-allowed">
              {loading ? (
                <><Loader2 className="w-4 h-4 animate-spin" /><span>Saving...</span></>
              ) : (
                <><Sparkles className="w-4 h-4" /><span>Generate AI Roadmap</span></>
              )}
            </button>
          )}
        </div>
      </div>
    </main>
  );
}
