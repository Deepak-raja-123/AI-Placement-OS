// store/useStore.ts
import { create } from 'zustand';
import { UserProfile, ReadinessBreakdown, Task } from '@/types';

interface AppState {
  user: UserProfile | null;
  readiness: ReadinessBreakdown;
  streakDays: number;
  xp: number;
  coins: number;
  tasks: Task[];
  setUser: (user: UserProfile) => void;
  toggleTask: (taskId: string) => void;
}

export const useStore = create<AppState>((set) => ({
  user: {
    id: 'usr_1',
    fullName: 'Alex Vance',
    email: 'alex.vance@university.edu',
    college: 'Institute of Technology',
    degree: 'B.Tech',
    department: 'Computer Science',
    currentYear: 'Third Year',
    cgpa: 8.8,
    backlogs: 0,
    programmingLanguages: ['Python', 'Java', 'JavaScript'],
    technologies: ['React', 'Node.js', 'PostgreSQL'],
    knownSkills: ['DSA', 'Web Dev', 'SQL'],
    dreamCompany: 'Zoho',
    dreamPackage: '15 LPA',
    availableDailyHours: 4,
    codingLevel: 'Intermediate',
    englishLevel: 'Intermediate',
    aptitudeLevel: 'Intermediate',
  },
  readiness: {
    overall: 74,
    coding: 80,
    communication: 61,
    resume: 92,
    technical: 70,
    projects: 75,
    github: 68,
    linkedin: 83,
    aptitude: 65,
  },
  streakDays: 14,
  xp: 3450,
  coins: 480,
  tasks: [
    { id: '1', title: 'Solve 2 LeetCode Medium (Array/Strings)', category: 'Coding', durationMinutes: 45, completed: false, xpReward: 50 },
    { id: '2', title: 'Practice 15 Quantitative Aptitude Questions', category: 'Aptitude', durationMinutes: 30, completed: true, xpReward: 30 },
    { id: '3', title: 'Record a 2-min AI Mock Voice Speech', category: 'Communication', durationMinutes: 15, completed: false, xpReward: 40 },
    { id: '4', title: 'Optimize GitHub Readme & Star Repos', category: 'Resume', durationMinutes: 20, completed: false, xpReward: 25 },
  ],
  setUser: (user) => set({ user }),
  toggleTask: (taskId) =>
    set((state) => ({
      tasks: state.tasks.map((task) =>
        task.id === taskId ? { ...task, completed: !task.completed } : task
      ),
    })),
}));