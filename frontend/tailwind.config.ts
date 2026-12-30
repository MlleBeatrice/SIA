import type { Config } from 'tailwindcss';

const config: Config = {
  darkMode: ['class'],
  content: [
    './pages/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './app/**/*.{ts,tsx}',
    './src/**/*.{ts,tsx}',
  ],
  theme: {
    container: {
      center: true,
      padding: '2rem',
      screens: {
        '2xl': '1400px',
      },
    },
    extend: {
      colors: {
        // SIA Brand Colors — palette entièrement orange
        primary: {
          DEFAULT: '#F97316',
          light: '#FB923C',
          dark: '#EA580C',
        },
        secondary: {
          DEFAULT: '#EA580C',
          light: '#F97316',
          dark: '#C2410C',
        },
        accent: {
          DEFAULT: '#C2410C',
          light: '#F97316',
          dark: '#9A3412',
        },
        // Nuance orange claire (variété, sans jaune)
        cyan: {
          DEFAULT: '#FB923C',
          light: '#FDBA74',
          dark: '#F97316',
        },
        gold: {
          DEFAULT: '#EA580C',
          light: '#FB923C',
          dark: '#C2410C',
          soft: '#FFEDD5',
        },
        surface: {
          DEFAULT: '#FFF7ED',
          light: '#FFFFFF',
          dark: '#FFEDD5',
        },
        midnight: '#1A0E06',
        navy: '#3A220F',
        slate: '#7C5A46',
        silver: '#E7D5C7',

        // Functional colors
        border: 'hsl(var(--border))',
        input: 'hsl(var(--input))',
        ring: 'hsl(var(--ring))',
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        destructive: {
          DEFAULT: 'hsl(var(--destructive))',
          foreground: 'hsl(var(--destructive-foreground))',
        },
        muted: {
          DEFAULT: 'hsl(var(--muted))',
          foreground: 'hsl(var(--muted-foreground))',
        },
        popover: {
          DEFAULT: 'hsl(var(--popover))',
          foreground: 'hsl(var(--popover-foreground))',
        },
        card: {
          DEFAULT: 'hsl(var(--card))',
          foreground: 'hsl(var(--card-foreground))',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        heading: ['"Space Grotesk"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'Consolas', 'monospace'],
      },
      backgroundImage: {
        'gradient-sia': 'linear-gradient(135deg, #FDBA74 0%, #F97316 50%, #C2410C 100%)',
        'gradient-gold': 'linear-gradient(135deg, #FB923C 0%, #F97316 55%, #EA580C 100%)',
        'gradient-hero':
          'radial-gradient(circle at top left, #EA580C 0%, transparent 45%), radial-gradient(circle at bottom right, #F97316 0%, transparent 45%), radial-gradient(circle at 70% 15%, rgba(253,186,116,0.22) 0%, transparent 32%), #1A0E06',
      },
      borderRadius: {
        lg: 'var(--radius)',
        md: 'calc(var(--radius) - 2px)',
        sm: 'calc(var(--radius) - 4px)',
      },
      keyframes: {
        'accordion-down': {
          from: { height: '0' },
          to: { height: 'var(--radix-accordion-content-height)' },
        },
        'accordion-up': {
          from: { height: 'var(--radix-accordion-content-height)' },
          to: { height: '0' },
        },
      },
      animation: {
        'accordion-down': 'accordion-down 0.2s ease-out',
        'accordion-up': 'accordion-up 0.2s ease-out',
      },
    },
  },
  plugins: [require('tailwindcss-animate')],
};

export default config;
