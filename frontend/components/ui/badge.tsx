import * as React from 'react';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/lib/utils';

const badgeVariants = cva(
  'inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium transition-colors',
  {
    variants: {
      variant: {
        default:     'border-transparent bg-gradient-sia text-white',
        secondary:   'border-transparent bg-secondary/10 text-secondary',
        accent:      'border-transparent bg-accent/10 text-accent',
        gold:        'border-transparent bg-gold/15 text-gold-dark',
        success:     'border-transparent bg-green-100 text-green-700',
        warning:     'border-transparent bg-orange-100 text-orange-700',
        destructive: 'border-transparent bg-red-100 text-red-700',
        outline:     'border-border text-text',
      },
    },
    defaultVariants: {
      variant: 'default',
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return <div className={cn(badgeVariants({ variant }), className)} {...props} />;
}

export { Badge, badgeVariants };
