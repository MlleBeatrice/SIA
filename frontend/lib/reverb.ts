/**
 * SIA Reverb Client (Laravel Reverb WebSocket)
 *
 * Real-time pipeline progress updates streamed from the backend.
 */

import Echo from 'laravel-echo';
import Pusher from 'pusher-js';

declare global {
  interface Window {
    Pusher: typeof Pusher;
    Echo: Echo | undefined;
  }
}

if (typeof window !== 'undefined') {
  window.Pusher = Pusher;
}

let echoInstance: Echo | null = null;

export function getEcho(): Echo {
  if (!echoInstance && typeof window !== 'undefined') {
    const token = localStorage.getItem('sia_token');

    echoInstance = new Echo({
      broadcaster: 'reverb',
      key: process.env.NEXT_PUBLIC_REVERB_KEY,
      wsHost: process.env.NEXT_PUBLIC_REVERB_HOST || 'localhost',
      wsPort: parseInt(process.env.NEXT_PUBLIC_REVERB_PORT || '8080'),
      wssPort: parseInt(process.env.NEXT_PUBLIC_REVERB_PORT || '8080'),
      forceTLS: (process.env.NEXT_PUBLIC_REVERB_SCHEME || 'http') === 'https',
      enabledTransports: ['ws', 'wss'],
      authEndpoint: `${process.env.NEXT_PUBLIC_API_URL}/broadcasting/auth`,
      auth: {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      },
    });
  }

  return echoInstance!;
}

export function disconnectEcho(): void {
  if (echoInstance) {
    echoInstance.disconnect();
    echoInstance = null;
  }
}

/**
 * Subscribe to a course's pipeline progress updates.
 */
export function subscribeToPipeline(
  courseId: number,
  onProgress: (data: PipelineProgress) => void
): () => void {
  const echo = getEcho();

  echo
    .private(`pipeline.${courseId}`)
    .listen('.pipeline.progress', (data: PipelineProgress) => {
      onProgress(data);
    });

  return () => {
    echo.leave(`pipeline.${courseId}`);
  };
}

export interface PipelineProgress {
  course_id: number;
  step: string;
  step_label: string;
  progress: number;
  status: 'pending' | 'processing' | 'done' | 'failed' | 'awaiting_validation';
  message: string;
  timestamp: string;
}
