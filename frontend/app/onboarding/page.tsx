'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Bot, CheckCircle2, ChevronRight, GraduationCap, Target, Code, Sparkles } from 'lucide-react';

export default function OnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);

  return (
    <main className="min-h-screen bg-slate-950 flex flex-col items-center justify-center p-4">
      <div className="w-full max-w-2xl glass-panel p-8 rounded-2xl border border-slate-800/80 shadow-2xl relative">
        {/* Step Indicator Header */}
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
              <div
                key={s}
                className={`w-8 h-2 rounded-full transition-all ${
                  s <= step ? 'bg-indigo-500' : 'bg-slate-800'
                }`}
              />
            ))}
          </div>
        </div>

        {/* Step 1: Academic Profile */}
        {step === 1 && (
          <div className="space-y-4">
            <h3 className="text-slate-200 font-semibold flex items-center gap-2">
              <GraduationCap className="w-5 h-5 text-indigo-400" />
              Academic Background
            </h3>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">College / University</label>
                <input
                  type="text"
                  defaultValue="IIT Bombay / National Institute"
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Current Academic Year</label>
                <select className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200">
                  <option>First Year</option>
                  <option>Second Year</option>
                  <option selected>Third Year</option>
                  <option>Final Year</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">CGPA</label>
                <input
                  type="number"
                  step="0.1"
                  defaultValue="8.8"
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Active Backlogs</label>
                <input
                  type="number"
                  defaultValue="0"
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200"
                />
              </div>
            </div>
          </div>
        )}

        {/* Step 2: Target & Goals */}
        {step === 2 && (
          <div className="space-y-4">
            <h3 className="text-slate-200 font-semibold flex items-center gap-2">
              <Target className="w-5 h-5 text-indigo-400" />
              Placement Aspirations
            </h3>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Dream Target Company</label>
                <input
                  type="text"
                  defaultValue="Zoho / Google / TCS"
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Target Package (LPA)</label>
                <input
                  type="text"
                  defaultValue="15 LPA"
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-400 mb-1">Daily Study Availability (Hours)</label>
              <input
                type="number"
                defaultValue="4"
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200"
              />
            </div>
          </div>
        )}

        {/* Step 3: Self Evaluation */}
        {step === 3 && (
          <div className="space-y-4">
            <h3 className="text-slate-200 font-semibold flex items-center gap-2">
              <Code className="w-5 h-5 text-indigo-400" />
              Skills & Assessment Level
            </h3>

            <div className="grid grid-cols-3 gap-3">
              {['Coding Skill', 'English Comm.', 'Aptitude'].map((item) => (
                <div key={item} className="bg-slate-900 p-3 rounded-xl border border-slate-800">
                  <span className="text-xs font-semibold text-slate-300 block mb-2">{item}</span>
                  <select className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-slate-200">
                    <option>Beginner</option>
                    <option selected>Intermediate</option>
                    <option>Advanced</option>
                  </select>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex items-center justify-between mt-8 pt-4 border-t border-slate-800">
          {step > 1 ? (
            <button
              onClick={() => setStep(step - 1)}
              className="px-5 py-2.5 rounded-xl border border-slate-800 text-slate-300 text-sm font-semibold hover:bg-slate-800/40"
            >
              Back
            </button>
          ) : <div />}

          {step < 3 ? (
            <button
              onClick={() => setStep(step + 1)}
              className="px-6 py-2.5 rounded-xl gradient-button text-white text-sm font-semibold flex items-center gap-2"
            >
              <span>Next Step</span>
              <ChevronRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              onClick={() => router.push('/dashboard')}
              className="px-6 py-2.5 rounded-xl gradient-button text-white text-sm font-semibold flex items-center gap-2"
            >
              <Sparkles className="w-4 h-4" />
              <span>Generate AI Roadmap</span>
            </button>
          )}
        </div>
      </div>
    </main>
  );
}