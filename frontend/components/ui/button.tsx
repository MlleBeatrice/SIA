import * as React from 'react';
import { Slot } from '@radix-ui/react-slot';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/lib/utils';

const buttonVariants = cva(
  'inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-lg text-sm font-medium transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 active:scale-95',
  {
    variants: {
      variant: {
        default:
          'bg-gradient-sia text-white shadow hover:shadow-lg hover:scale-105',
        gold:
          'bg-gradient-gold text-navy font-semibold shadow-[0_4px_14px_rgba(245,158,11,0.35)] hover:shadow-[0_6px_20px_rgba(245,158,11,0.45)] hover:scale-105',
        secondary:
          'bg-secondary text-white hover:bg-secondary/90',
        outline:
          'border border-border bg-background hover:bg-surface hover:text-primary',
        ghost:
          'hover:bg-surface hover:text-primary',
        link:
          'text-primary underline-offset-4 hover:underline',
        destructive:
          'bg-red-500 text-white hover:bg-red-600',
        glass:
          'bg-white/10 backdrop-blur-sm border border-white/20 text-white hover:bg-white/20',
      },
      size: {
        default: 'h-10 px-5 py-2',
        sm:      'h-8 rounded-md px-3 text-xs',
        lg:      'h-12 rounded-lg px-8 text-base',
        xl:      'h-14 rounded-xl px-10 text-lg',
        icon:    'h-10 w-10',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'default',
    },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : 'button';
    return (
      <Comp
        className={cn(buttonVariants({ variant, size, className }))}
        ref={ref}
        {...props}
      />
    );
  }
);
Button.displayName = 'Button';

export { Button, buttonVariants };
