/**
 * SIA Custom Hooks
 */

'use client';

import { useEffect, useState, useCallback } from 'react';
import { useAuthStore } from './store';
import { subscribeToPipeline, PipelineProgress } from './reverb';
import { authApi } from './api';

// -------------------------------------------------------------------------
// Auth hook
// -------------------------------------------------------------------------

export function useAuth() {
  const { user, token, isAuthenticated, setUser, setToken, logout } = useAuthStore();

  const refreshUser = useCallback(async () => {
    try {
      const res = await authApi.me();
      setUser(res.data.user);
    } catch {
      logout();
    }
  }, [setUser, logout]);

  return { user, token, isAuthenticated, refreshUser, logout };
}

// -------------------------------------------------------------------------
// Pipeline hook
// -------------------------------------------------------------------------

export function usePipeline(courseId: number | null) {
  const [steps, setSteps] = useState<PipelineProgress[]>([]);
  const [progress, setProgress] = useState(0);
  const [message, setMessage] = useState('');
  const [isComplete, setIsComplete] = useState(false);
  const [isFailed, setIsFailed] = useState(false);
  const [awaitingValidation, setAwaitingValidation] = useState(false);

  useEffect(() => {
    if (!courseId) return;

    const unsubscribe = subscribeToPipeline(courseId, (data) => {
      setSteps((prev) => {
        const idx = prev.findIndex((s) => s.step === data.step);
        return idx >= 0
          ? prev.map((s) => (s.step === data.step ? data : s))
          : [...prev, data];
      });
      setProgress(data.progress);
      setMessage(data.message);

      if (data.status === 'failed') setIsFailed(true);
      if (data.progress === 100 && data.status === 'done') setIsComplete(true);
      if (data.status === 'awaiting_validation') setAwaitingValidation(true);
    });

    return unsubscribe;
  }, [courseId]);

  const reset = useCallback(() => {
    setSteps([]);
    setProgress(0);
    setMessage('');
    setIsComplete(false);
    setIsFailed(false);
    setAwaitingValidation(false);
  }, []);

  return { steps, progress, message, isComplete, isFailed, awaitingValidation, reset };
}

// -------------------------------------------------------------------------
// Media query hook (responsive)
// -------------------------------------------------------------------------

export function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(false);

  useEffect(() => {
    const media = window.matchMedia(query);
    setMatches(media.matches);
    const listener = (e: MediaQueryListEvent) => setMatches(e.matches);
    media.addEventListener('change', listener);
    return () => media.removeEventListener('change', listener);
  }, [query]);

  return matches;
}

export function useIsMobile() {
  return useMediaQuery('(max-width: 768px)');
}
