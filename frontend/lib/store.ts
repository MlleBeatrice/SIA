/**
 * SIA Global State — Zustand
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

// -------------------------------------------------------------------------
// Types
// -------------------------------------------------------------------------

export interface User {
  id: number;
  name: string;
  email: string;
  role: 'student' | 'teacher' | 'school';
  level: 'middle_school' | 'high_school' | 'university' | 'professional';
  field_of_study: string | null;
  learning_goals: string[];
  preferred_comic_style: 'cartoon' | 'realistic' | 'manga' | 'minimalist';
  onboarding_completed: boolean;
  settings: UserSettings | null;
  created_at: string;
}

export interface UserSettings {
  theme: 'light' | 'dark';
  language: 'fr' | 'en';
  notifications_email: boolean;
  notifications_browser: boolean;
  font_size: 'normal' | 'large' | 'xlarge';
  quiz_timer: boolean;
  auto_play_comic: boolean;
}

export interface Course {
  id: number;
  title: string;
  status: CourseStatus;
  pipeline_progress: number;
  source_type: 'pdf' | 'text';
  level: string;
  preferred_comic_style: string;
  error_message: string | null;
  created_at: string;
  comic?: { id: number; cover_url: string | null; status: string } | null;
  quiz?: { id: number; total_questions: number } | null;
}

export type CourseStatus =
  | 'pending'
  | 'extracting'
  | 'summarizing'
  | 'writing_story'
  | 'awaiting_validation'
  | 'generating_scenes'
  | 'generating_images'
  | 'assembling_comic'
  | 'generating_quiz'
  | 'completed'
  | 'failed';

export interface PipelineStep {
  step: string;
  step_label: string;
  progress: number;
  status: 'pending' | 'processing' | 'done' | 'failed' | 'awaiting_validation';
  message: string;
  timestamp: string;
}

// -------------------------------------------------------------------------
// Auth Store
// -------------------------------------------------------------------------

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  setUser: (user: User) => void;
  setToken: (token: string) => void;
  logout: () => void;
  updateUser: (partial: Partial<User>) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,

      setUser: (user) => set({ user, isAuthenticated: true }),

      setToken: (token) => {
        if (typeof window !== 'undefined') {
          localStorage.setItem('sia_token', token);
        }
        set({ token });
      },

      logout: () => {
        if (typeof window !== 'undefined') {
          localStorage.removeItem('sia_token');
        }
        set({ user: null, token: null, isAuthenticated: false });
      },

      updateUser: (partial) =>
        set((state) => ({
          user: state.user ? { ...state.user, ...partial } : null,
        })),
    }),
    {
      name: 'sia-auth',
      partialize: (state) => ({ token: state.token, user: state.user }),
    }
  )
);

// -------------------------------------------------------------------------
// Pipeline Store
// -------------------------------------------------------------------------

interface PipelineState {
  activeCourseId: number | null;
  steps: PipelineStep[];
  overallProgress: number;
  currentMessage: string;
  setActiveCourse: (courseId: number | null) => void;
  addStep: (step: PipelineStep) => void;
  reset: () => void;
}

export const usePipelineStore = create<PipelineState>((set) => ({
  activeCourseId: null,
  steps: [],
  overallProgress: 0,
  currentMessage: '',

  setActiveCourse: (courseId) => set({ activeCourseId: courseId }),

  addStep: (step) =>
    set((state) => {
      const existing = state.steps.findIndex((s) => s.step === step.step);
      const updated =
        existing >= 0
          ? state.steps.map((s) => (s.step === step.step ? step : s))
          : [...state.steps, step];
      return {
        steps: updated,
        overallProgress: step.progress,
        currentMessage: step.message,
      };
    }),

  reset: () =>
    set({ activeCourseId: null, steps: [], overallProgress: 0, currentMessage: '' }),
}));

// -------------------------------------------------------------------------
// UI Store
// -------------------------------------------------------------------------

interface UIState {
  sidebarOpen: boolean;
  setSidebarOpen: (open: boolean) => void;
  toggleSidebar: () => void;
}

export const useUIStore = create<UIState>((set) => ({
  sidebarOpen: true,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
}));
