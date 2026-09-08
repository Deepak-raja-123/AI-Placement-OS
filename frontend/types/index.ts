// types/index.ts

export type AcademicYear = 'First Year' | 'Second Year' | 'Third Year' | 'Final Year';
export type SkillLevel = 'Beginner' | 'Intermediate' | 'Advanced';

export interface UserProfile {
  id: string;
  fullName: string;
  email: string;
  college: string;
  degree: string;
  department: string;
  currentYear: AcademicYear;
  cgpa: number;
  backlogs: number;
  programmingLanguages: string[];
  technologies: string[];
  knownSkills: string[];
  githubUrl?: string;
  linkedinUrl?: string;
  portfolioUrl?: string;
  dreamCompany: string;
  dreamPackage: string; // e.g. "12 LPA"
  availableDailyHours: number;
  codingLevel: SkillLevel;
  englishLevel: SkillLevel;
  aptitudeLevel: SkillLevel;
}

export interface ReadinessBreakdown {
  overall: number;
  coding: number;
  communication: number;
  resume: number;
  technical: number;
  projects: number;
  github: number;
  linkedin: number;
  aptitude: number;
}

export interface Task {
  id: string;
  title: string;
  category: 'Coding' | 'Aptitude' | 'Communication' | 'Resume' | 'Interview';
  durationMinutes: number;
  completed: boolean;
  xpReward: number;
}

export interface RoadmapItem {
  id: string;
  title: string;
  description: string;
  category: string;
  year: AcademicYear;
  status: 'completed' | 'in-progress' | 'locked';
  estimatedWeeks: number;
  topics: string[];
}

export interface ChatMessage {
  id: string;
  sender: 'user' | 'ai';
  text: string;
  timestamp: string;
  suggestions?: string[];
}