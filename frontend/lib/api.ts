/**
 * SIA API Client
 *
 * All API calls go through this module.
 * The base URL comes from environment variables only.
 */

import axios, { AxiosError, AxiosInstance, InternalAxiosRequestConfig } from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

const api: AxiosInstance = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
  withCredentials: true,
});

// Attach auth token on every request
api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('sia_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Handle 401 globally
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401 && typeof window !== 'undefined') {
      localStorage.removeItem('sia_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// -------------------------------------------------------------------------
// Auth
// -------------------------------------------------------------------------

export const authApi = {
  register: (data: { name: string; email: string; password: string; password_confirmation: string }) =>
    api.post('/register', data),
  login: (data: { email: string; password: string }) =>
    api.post('/login', data),
  logout: () =>
    api.post('/logout'),
  me: () =>
    api.get('/user'),
};

// -------------------------------------------------------------------------
// User profile & onboarding
// -------------------------------------------------------------------------

export const userApi = {
  getProfile: () =>
    api.get('/user/profile'),
  updateProfile: (data: Partial<UserProfile>) =>
    api.put('/user/profile', data),
  getStats: () =>
    api.get('/user/stats'),
  onboardingStep: (step: number, data: Partial<OnboardingStepData>) =>
    api.post('/onboarding/step', { step, ...data }),
};

// -------------------------------------------------------------------------
// Courses
// -------------------------------------------------------------------------

export const courseApi = {
  list: (page = 1) =>
    api.get(`/courses?page=${page}`),
  get: (id: number) =>
    api.get(`/courses/${id}`),
  getStatus: (id: number) =>
    api.get(`/courses/${id}/status`),
  create: (data: FormData) =>
    api.post('/courses', data, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  validateStory: (id: number, content: string) =>
    api.post(`/courses/${id}/validate-story`, { content }),
  delete: (id: number) =>
    api.delete(`/courses/${id}`),
  submitFeedback: (id: number, data: { rating: number; comment?: string }) =>
    api.post(`/courses/${id}/feedback`, data),
};

// -------------------------------------------------------------------------
// Comic
// -------------------------------------------------------------------------

export const comicApi = {
  get: (courseId: number) =>
    api.get(`/courses/${courseId}/comic`),
};

// -------------------------------------------------------------------------
// Quiz
// -------------------------------------------------------------------------

export const quizApi = {
  get: (courseId: number) =>
    api.get(`/courses/${courseId}/quiz`),
  submit: (quizId: number, data: QuizSubmission) =>
    api.post(`/quizzes/${quizId}/submit`, data),
};

// -------------------------------------------------------------------------
// Types
// -------------------------------------------------------------------------

export interface UserProfile {
  name: string;
  level: 'middle_school' | 'high_school' | 'university' | 'professional';
  field_of_study?: string;
  learning_goals?: string[];
  preferred_comic_style: 'cartoon' | 'realistic' | 'manga' | 'minimalist';
  settings?: Record<string, unknown>;
}

export interface OnboardingStepData {
  level?: string;
  field_of_study?: string;
  learning_goals?: string[];
  preferred_comic_style?: string;
}

export interface QuizSubmission {
  answers: { question_id: number; chosen: string }[];
  duration_seconds?: number;
}

export default api;
