'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Image from 'next/image';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowRight, ArrowLeft, BookOpen, Target, Palette, Upload } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { userApi } from '@/lib/api';
import { useAuthStore } from '@/lib/store';
import { cn } from '@/lib/utils';

const LEVELS = [
  { value: 'middle_school', label: 'Collège', icon: '📚', desc: '11-15 ans' },
  { value: 'high_school',   label: 'Lycée',   icon: '🎓', desc: '15-18 ans' },
  { value: 'university',    label: 'Université', icon: '🏛', desc: 'Enseignement supérieur' },
  { value: 'professional',  label: 'Professionnel', icon: '💼', desc: 'Formation continue' },
];

const GOALS = [
  { value: 'exam_prep',       label: 'Préparer un examen',     icon: Target },
  { value: 'personal_interest', label: 'Apprendre par plaisir', icon: BookOpen },
  { value: 'teaching_others',  label: 'Enseigner à d\'autres',  icon: Palette },
];

const STYLES = [
  {
    value: 'cartoon',
    label: 'Cartoon',
    desc: 'Coloré, expressif, accessible',
    preview: '🎨',
    colors: 'from-orange-400 to-orange-600',
  },
  {
    value: 'realistic',
    label: 'Réaliste',
    desc: 'Détaillé, naturel, immersif',
    preview: '🖼',
    colors: 'from-orange-500 to-orange-700',
  },
  {
    value: 'manga',
    label: 'Manga',
    desc: 'Japonais, dynamique, expressif',
    preview: '⛩',
    colors: 'from-orange-600 to-orange-900',
  },
  {
    value: 'minimalist',
    label: 'Minimaliste',
    desc: 'Épuré, clair, moderne',
    preview: '◻',
    colors: 'from-slate-400 to-gray-400',
  },
];

export default function OnboardingPage() {
  const router = useRouter();
  const { user, updateUser } = useAuthStore();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);

  const [level, setLevel] = useState(user?.level || 'high_school');
  const [fieldOfStudy, setFieldOfStudy] = useState(user?.field_of_study || '');
  const [goals, setGoals] = useState<string[]>(user?.learning_goals || []);
  const [comicStyle, setComicStyle] = useState(user?.preferred_comic_style || 'cartoon');

  const totalSteps = 4;

  const toggleGoal = (val: string) => {
    setGoals((prev) =>
      prev.includes(val) ? prev.filter((g) => g !== val) : [...prev, val]
    );
  };

  const handleNext = async () => {
    setLoading(true);
    try {
      const payload: Record<string, unknown> = {};
      if (step === 2) {
        payload.level = level;
        payload.field_of_study = fieldOfStudy;
        payload.learning_goals = goals;
      }
      if (step === 3) {
        payload.preferred_comic_style = comicStyle;
      }

      await userApi.onboardingStep(step, payload);

      if (step === 2) updateUser({ level: level as any, field_of_study: fieldOfStudy, learning_goals: goals });
      if (step === 3) updateUser({ preferred_comic_style: comicStyle as any });
      if (step === 4) {
        await userApi.onboardingStep(4, {});
        updateUser({ onboarding_completed: true });
        router.push('/dashboard');
        return;
      }

      setStep((s) => s + 1);
    } catch {
      // silent — user can retry
    } finally {
      setLoading(false);
    }
  };

  const slideVariants = {
    enter: (dir: number) => ({ x: dir > 0 ? 60 : -60, opacity: 0 }),
    center: { x: 0, opacity: 1 },
    exit:  (dir: number) => ({ x: dir > 0 ? -60 : 60, opacity: 0 }),
  };

  return (
    <div className="min-h-screen bg-surface flex flex-col items-center justify-center p-6">
      <div className="w-full max-w-xl">
        {/* Logo */}
        <div className="flex justify-center mb-8">
          <Image src="/logo.png" alt="SIA" width={56} height={56} />
        </div>

        {/* Progress bar */}
        <div className="mb-8">
          <div className="flex justify-between text-xs text-text-light mb-2">
            <span>Étape {step} sur {totalSteps}</span>
            <span>{Math.round((step / totalSteps) * 100)}%</span>
          </div>
          <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-gradient-sia rounded-full"
              animate={{ width: `${(step / totalSteps) * 100}%` }}
              transition={{ duration: 0.4 }}
            />
          </div>
        </div>

        {/* Step content */}
        <div className="bg-white rounded-2xl shadow-sm border border-border p-8 min-h-[420px] flex flex-col">
          <AnimatePresence mode="wait" custom={1}>
            {step === 1 && (
              <motion.div
                key="step1"
                custom={1}
                variants={slideVariants}
                initial="enter"
                animate="center"
                exit="exit"
                transition={{ duration: 0.3 }}
                className="flex-1 flex flex-col items-center justify-center text-center"
              >
                <div className="w-20 h-20 rounded-full bg-gradient-sia flex items-center justify-center mb-6">
                  <BookOpen className="w-10 h-10 text-white" />
                </div>
                <h2 className="font-heading text-2xl font-bold text-navy mb-4">
                  Bienvenue sur SIA
                </h2>
                <p className="text-text-light leading-relaxed mb-6 max-w-sm">
                  En quelques étapes, nous allons personnaliser votre expérience pour que
                  chaque bande dessinée soit adaptée exactement à votre niveau et à vos objectifs.
                </p>
                <div className="grid grid-cols-3 gap-4 w-full max-w-sm text-sm">
                  {['Cours', 'Histoire', 'BD'].map((label, i) => (
                    <div key={i} className="flex flex-col items-center gap-1">
                      <div className="w-10 h-10 rounded-full bg-gradient-sia flex items-center justify-center text-white font-bold text-sm">
                        {i + 1}
                      </div>
                      <span className="text-text-light text-xs">{label}</span>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}

            {step === 2 && (
              <motion.div
                key="step2"
                custom={1}
                variants={slideVariants}
                initial="enter"
                animate="center"
                exit="exit"
                transition={{ duration: 0.3 }}
                className="flex-1 flex flex-col"
              >
                <h2 className="font-heading text-2xl font-bold text-navy mb-2">Votre profil</h2>
                <p className="text-text-light mb-6 text-sm">
                  Ces informations personnalisent les histoires et les quiz générés pour vous.
                </p>

                {/* Level */}
                <Label className="mb-2">Niveau d'études</Label>
                <div className="grid grid-cols-2 gap-2 mb-5">
                  {LEVELS.map((l) => (
                    <button
                      key={l.value}
                      type="button"
                      onClick={() => setLevel(l.value)}
                      className={cn(
                        'flex items-center gap-3 p-3 rounded-xl border text-left transition-all',
                        level === l.value
                          ? 'border-primary bg-primary/5 ring-2 ring-primary/20'
                          : 'border-border hover:border-primary/30'
                      )}
                    >
                      <span className="text-2xl">{l.icon}</span>
                      <div>
                        <p className="font-medium text-sm text-navy">{l.label}</p>
                        <p className="text-xs text-text-light">{l.desc}</p>
                      </div>
                    </button>
                  ))}
                </div>

                {/* Field of study */}
                <Label htmlFor="field" className="mb-2">Domaine d'étude (optionnel)</Label>
                <Input
                  id="field"
                  placeholder="ex : Mathématiques, Histoire, Biologie..."
                  value={fieldOfStudy}
                  onChange={(e) => setFieldOfStudy(e.target.value)}
                  className="mb-5"
                />

                {/* Goals */}
                <Label className="mb-2">Vos objectifs</Label>
                <div className="space-y-2">
                  {GOALS.map((g) => (
                    <button
                      key={g.value}
                      type="button"
                      onClick={() => toggleGoal(g.value)}
                      className={cn(
                        'w-full flex items-center gap-3 p-3 rounded-xl border text-left transition-all',
                        goals.includes(g.value)
                          ? 'border-primary bg-primary/5 ring-2 ring-primary/20'
                          : 'border-border hover:border-primary/30'
                      )}
                    >
                      <g.icon className="w-5 h-5 text-primary flex-shrink-0" />
                      <span className="font-medium text-sm text-navy">{g.label}</span>
                      {goals.includes(g.value) && (
                        <span className="ml-auto text-primary text-xs font-medium">Sélectionné</span>
                      )}
                    </button>
                  ))}
                </div>
              </motion.div>
            )}

            {step === 3 && (
              <motion.div
                key="step3"
                custom={1}
                variants={slideVariants}
                initial="enter"
                animate="center"
                exit="exit"
                transition={{ duration: 0.3 }}
                className="flex-1 flex flex-col"
              >
                <h2 className="font-heading text-2xl font-bold text-navy mb-2">Style visuel</h2>
                <p className="text-text-light mb-6 text-sm">
                  Quel style de bande dessinée préférez-vous ?
                </p>
                <div className="grid grid-cols-2 gap-3 flex-1">
                  {STYLES.map((s) => (
                    <button
                      key={s.value}
                      type="button"
                      onClick={() => setComicStyle(s.value)}
                      className={cn(
                        'flex flex-col items-center justify-center gap-3 p-5 rounded-2xl border transition-all',
                        comicStyle === s.value
                          ? 'border-primary ring-2 ring-primary/20 bg-primary/5'
                          : 'border-border hover:border-primary/30'
                      )}
                    >
                      <div className={cn('w-14 h-14 rounded-full bg-gradient-to-br flex items-center justify-center text-3xl', s.colors)}>
                        {s.preview}
                      </div>
                      <div className="text-center">
                        <p className="font-semibold text-navy text-sm">{s.label}</p>
                        <p className="text-xs text-text-light mt-0.5">{s.desc}</p>
                      </div>
                    </button>
                  ))}
                </div>
              </motion.div>
            )}

            {step === 4 && (
              <motion.div
                key="step4"
                custom={1}
                variants={slideVariants}
                initial="enter"
                animate="center"
                exit="exit"
                transition={{ duration: 0.3 }}
                className="flex-1 flex flex-col items-center justify-center text-center"
              >
                <div className="w-20 h-20 rounded-full bg-gradient-sia flex items-center justify-center mb-6">
                  <Upload className="w-10 h-10 text-white" />
                </div>
                <h2 className="font-heading text-2xl font-bold text-navy mb-4">
                  Prêt à commencer
                </h2>
                <p className="text-text-light leading-relaxed mb-8 max-w-sm">
                  Votre profil est configuré. Importez votre premier cours pour créer
                  votre première bande dessinée.
                </p>
                <div className="space-y-3 w-full max-w-xs">
                  <Button className="w-full" size="lg" onClick={handleNext} disabled={loading}>
                    Importer mon premier cours
                    <ArrowRight className="w-4 h-4" />
                  </Button>
                  <Button
                    variant="outline"
                    className="w-full"
                    size="lg"
                    onClick={async () => {
                      await userApi.onboardingStep(4, {});
                      updateUser({ onboarding_completed: true });
                      router.push('/dashboard');
                    }}
                  >
                    Explorer le tableau de bord
                  </Button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Navigation */}
          {step < 4 && (
            <div className="flex justify-between items-center mt-6 pt-4 border-t border-border">
              <Button
                variant="ghost"
                onClick={() => setStep((s) => Math.max(1, s - 1))}
                disabled={step === 1}
              >
                <ArrowLeft className="w-4 h-4" />
                Retour
              </Button>
              <Button onClick={handleNext} disabled={loading}>
                {loading ? 'Enregistrement...' : step === 3 ? 'Terminer' : 'Continuer'}
                <ArrowRight className="w-4 h-4" />
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
