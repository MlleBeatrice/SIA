'use client';

import * as React from 'react';
import { cn } from '@/lib/utils';
import { motion } from 'framer-motion';

interface ProgressProps extends React.HTMLAttributes<HTMLDivElement> {
  value?: number;
  showLabel?: boolean;
}

const Progress = React.forwardRef<HTMLDivElement, ProgressProps>(
  ({ className, value = 0, showLabel = false, ...props }, ref) => (
    <div ref={ref} className={cn('relative', className)} {...props}>
      <div className="h-2 w-full overflow-hidden rounded-full bg-surface">
        <motion.div
          className="h-full bg-gradient-sia rounded-full"
          initial={{ width: 0 }}
          animate={{ width: `${Math.min(100, Math.max(0, value))}%` }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
        />
      </div>
      {showLabel && (
        <span className="absolute right-0 -top-6 text-xs font-mono text-text-light">
          {value}%
        </span>
      )}
    </div>
  )
);
Progress.displayName = 'Progress';

export { Progress };
