'use client';

import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { Loader2, Save, User, Palette, Bell, BookOpen } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { useToast } from '@/components/ui/toast';
import { userApi } from '@/lib/api';
import { useAuthStore } from '@/lib/store';
import { cn } from '@/lib/utils';

const LEVELS = [
  { value: 'middle_school', label: 'Collège' },
  { value: 'high_school',   label: 'Lycée' },
  { value: 'university',    label: 'Université' },
  { value: 'professional',  label: 'Professionnel' },
];

const STYLES = [
  { value: 'cartoon',    label: 'Cartoon' },
  { value: 'realistic',  label: 'Réaliste' },
  { value: 'manga',      label: 'Manga' },
  { value: 'minimalist', label: 'Minimaliste' },
];

const GOALS = [
  { value: 'exam_prep',         label: 'Préparer un examen' },
  { value: 'personal_interest', label: 'Apprendre par plaisir' },
  { value: 'teaching_others',   label: 'Enseigner à d\'autres' },
];

export default function SettingsPage() {
  const { user, updateUser } = useAuthStore();
  const { toast } = useToast();
  const [saving, setSaving] = useState(false);

  const [level, setLevel] = useState(user?.level || 'high_school');
  const [comicStyle, setComicStyle] = useState(user?.preferred_comic_style || 'cartoon');
  const [goals, setGoals] = useState<string[]>(user?.learning_goals || []);
  const [fieldOfStudy, setFieldOfStudy] = useState(user?.field_of_study || '');
  const [theme, setTheme] = useState(user?.settings?.theme || 'light');
  const [language, setLanguage] = useState(user?.settings?.language || 'fr');
  const [notifEmail, setNotifEmail] = useState(user?.settings?.notifications_email ?? true);
  const [fontSize, setFontSize] = useState(user?.settings?.font_size || 'normal');

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm({
    defaultValues: { name: user?.name || '' },
  });

  const toggleGoal = (val: string) =>
    setGoals((prev) => prev.includes(val) ? prev.filter((g) => g !== val) : [...prev, val]);

  const onSave = async (formData: { name: string }) => {
    setSaving(true);
    try {
      const res = await userApi.updateProfile({
        name: formData.name,
        level: level as any,
        field_of_study: fieldOfStudy,
        learning_goals: goals,
        preferred_comic_style: comicStyle as any,
        settings: {
          theme, language,
          notifications_email: notifEmail,
          font_size: fontSize,
        } as any,
      });
      updateUser(res.data.user);
      toast({ type: 'success', title: 'Paramètres enregistrés.' });
    } catch {
      toast({ type: 'error', title: 'Erreur', description: 'Impossible d\'enregistrer.' });
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="font-heading text-3xl font-bold text-navy">Paramètres</h1>
        <p className="text-text-light mt-1">Gérez votre profil et vos préférences</p>
      </div>

      <form onSubmit={handleSubmit(onSave)} className="space-y-6">

        {/* Profile */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <User className="w-5 h-5 text-primary" /> Profil
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="name">Nom</Label>
              <Input
                id="name"
                className="mt-1"
                {...register('name', { required: 'Requis' })}
              />
              {errors.name && <p className="text-red-500 text-xs mt-1">{errors.name.message}</p>}
            </div>

            <div>
              <Label>Niveau d'études</Label>
              <div className="grid grid-cols-2 gap-2 mt-2">
                {LEVELS.map((l) => (
                  <button
                    key={l.value}
                    type="button"
                    onClick={() => setLevel(l.value)}
                    className={cn(
                      'py-2.5 px-4 rounded-xl border text-sm font-medium transition-all',
                      level === l.value
                        ? 'border-primary bg-primary/5 text-primary ring-2 ring-primary/20'
                        : 'border-border hover:border-primary/30 text-text-light'
                    )}
                  >
                    {l.label}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <Label htmlFor="field">Domaine d'étude</Label>
              <Input
                id="field"
                value={fieldOfStudy}
                onChange={(e) => setFieldOfStudy(e.target.value)}
                placeholder="ex : Mathématiques, Histoire..."
                className="mt-1"
              />
            </div>

            <div>
              <Label>Objectifs d'apprentissage</Label>
              <div className="space-y-2 mt-2">
                {GOALS.map((g) => (
                  <button
                    key={g.value}
                    type="button"
                    onClick={() => toggleGoal(g.value)}
                    className={cn(
                      'w-full flex items-center gap-3 px-4 py-2.5 rounded-xl border text-left text-sm transition-all',
                      goals.includes(g.value)
                        ? 'border-primary bg-primary/5 text-primary font-medium'
                        : 'border-border hover:border-primary/30 text-text-light'
                    )}
                  >
                    <span
                      className={cn(
                        'w-4 h-4 rounded border flex-shrink-0 flex items-center justify-center text-xs',
                        goals.includes(g.value) ? 'bg-primary border-primary text-white' : 'border-border'
                      )}
                    >
                      {goals.includes(g.value) && '✓'}
                    </span>
                    {g.label}
                  </button>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Visual preferences */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <Palette className="w-5 h-5 text-accent" /> Style visuel
            </CardTitle>
          </CardHeader>
          <CardContent>
            <Label>Style de bande dessinée préféré</Label>
            <div className="grid grid-cols-2 gap-2 mt-2">
              {STYLES.map((s) => (
                <button
                  key={s.value}
                  type="button"
                  onClick={() => setComicStyle(s.value)}
                  className={cn(
                    'py-2.5 px-4 rounded-xl border text-sm font-medium transition-all',
                    comicStyle === s.value
                      ? 'border-accent bg-accent/5 text-accent ring-2 ring-accent/20'
                      : 'border-border hover:border-accent/30 text-text-light'
                  )}
                >
                  {s.label}
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* App preferences */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <BookOpen className="w-5 h-5 text-secondary" /> Préférences
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Thème</Label>
              <div className="flex gap-2 mt-2">
                {(['light', 'dark'] as const).map((t) => (
                  <button
                    key={t}
                    type="button"
                    onClick={() => setTheme(t)}
                    className={cn(
                      'flex-1 py-2 rounded-xl border text-sm font-medium transition',
                      theme === t
                        ? 'border-primary bg-primary/5 text-primary'
                        : 'border-border text-text-light hover:border-primary/30'
                    )}
                  >
                    {t === 'light' ? 'Clair' : 'Sombre'}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <Label>Langue de l'interface</Label>
              <div className="flex gap-2 mt-2">
                {(['fr', 'en'] as const).map((l) => (
                  <button
                    key={l}
                    type="button"
                    onClick={() => setLanguage(l)}
                    className={cn(
                      'flex-1 py-2 rounded-xl border text-sm font-medium transition',
                      language === l
                        ? 'border-primary bg-primary/5 text-primary'
                        : 'border-border text-text-light hover:border-primary/30'
                    )}
                  >
                    {l === 'fr' ? 'Français' : 'English'}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <Label>Taille du texte</Label>
              <div className="flex gap-2 mt-2">
                {(['normal', 'large', 'xlarge'] as const).map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => setFontSize(s)}
                    className={cn(
                      'flex-1 py-2 rounded-xl border text-sm font-medium transition',
                      fontSize === s
                        ? 'border-primary bg-primary/5 text-primary'
                        : 'border-border text-text-light hover:border-primary/30'
                    )}
                  >
                    {s === 'normal' ? 'Normal' : s === 'large' ? 'Grand' : 'Très grand'}
                  </button>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Notifications */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <Bell className="w-5 h-5 text-cyan" /> Notifications
            </CardTitle>
          </CardHeader>
          <CardContent>
            <button
              type="button"
              onClick={() => setNotifEmail(!notifEmail)}
              className="flex items-center justify-between w-full"
            >
              <div>
                <p className="text-sm font-medium text-navy">Notifications par email</p>
                <p className="text-xs text-text-light">Recevoir un email quand votre BD est prête</p>
              </div>
              <div className={cn(
                'w-11 h-6 rounded-full transition-colors',
                notifEmail ? 'bg-primary' : 'bg-gray-200'
              )}>
                <div className={cn(
                  'w-5 h-5 rounded-full bg-white shadow-sm transition-transform m-0.5',
                  notifEmail ? 'translate-x-5' : 'translate-x-0'
                )} />
              </div>
            </button>
          </CardContent>
        </Card>

        <Button type="submit" size="lg" className="w-full" disabled={saving || isSubmitting}>
          {saving ? (
            <><Loader2 className="w-4 h-4 animate-spin" /> Enregistrement...</>
          ) : (
            <><Save className="w-4 h-4" /> Enregistrer les paramètres</>
          )}
        </Button>
      </form>
    </div>
  );
}
