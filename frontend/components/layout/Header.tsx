'use client';

import { Bell, Search } from 'lucide-react';
import { useAuthStore } from '@/lib/store';
import { getInitials } from '@/lib/utils';

export default function Header({ title }: { title?: string }) {
  const { user } = useAuthStore();

  return (
    <header className="h-16 flex items-center justify-between px-6 bg-white border-b border-border flex-shrink-0">
      {title && (
        <h1 className="font-heading text-xl font-semibold text-navy">{title}</h1>
      )}

      <div className="ml-auto flex items-center gap-3">
        {/* Notification bell (V2) */}
        <button
          className="w-9 h-9 rounded-xl hover:bg-surface transition flex items-center justify-center text-text-light"
          aria-label="Notifications"
        >
          <Bell className="w-5 h-5" />
        </button>

        {/* Avatar */}
        <div
          className="w-9 h-9 rounded-xl bg-gradient-sia flex items-center justify-center text-white text-sm font-bold"
          aria-label={user?.name}
        >
          {getInitials(user?.name || 'U')}
        </div>
      </div>
    </header>
  );
}
