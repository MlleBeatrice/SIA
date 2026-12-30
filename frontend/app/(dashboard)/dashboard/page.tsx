'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import { BookOpen, Trophy, Zap, Upload, ArrowRight, Clock, Plus } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { useAuthStore } from '@/lib/store';
import { courseApi, userApi } from '@/lib/api';
import { formatRelativeTime, getLevelLabel } from '@/lib/utils';
import type { Course } from '@/lib/store';

const STATUS_META: Record<string, { label: string; variant: any }> = {
  pending:             { label: 'En attente',    variant: 'outline' },
  extracting:          { label: 'Extraction',    variant: 'secondary' },
  summarizing:         { label: 'Résumé',        variant: 'secondary' },
  writing_story:       { label: 'Histoire',      variant: 'secondary' },
  awaiting_validation: { label: 'Votre action',  variant: 'warning' },
  generating_scenes:   { label: 'Scènes',        variant: 'secondary' },
  generating_images:   { label: 'Illustrations', variant: 'secondary' },
  assembling_comic:    { label: 'Assemblage',    variant: 'secondary' },
  generating_quiz:     { label: 'Quiz',          variant: 'secondary' },
  completed:           { label: 'Terminé',       variant: 'success' },
  failed:              { label: 'Échec',         variant: 'destructive' },
};

interface Stats {
  courses_imported: number;
  comics_generated: number;
  quizzes_completed: number;
  average_score: number | null;
}

export default function DashboardPage() {
  const { user } = useAuthStore();
  const [courses, setCourses] = useState<Course[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([courseApi.list(1), userApi.getStats()])
      .then(([coursesRes, statsRes]) => {
        setCourses(coursesRes.data.data || []);
        setStats(statsRes.data.stats);
      })
      .finally(() => setLoading(false));
  }, []);

  const recentCourses = courses.slice(0, 6);
  const firstName = user?.name?.split(' ')[0] || '';

  return (
    <div>
      {/* Welcome header */}
      <div className="flex items-start justify-between mb-8 gap-4">
        <div>
          <h1 className="font-heading text-3xl font-bold text-navy">
            Bonjour, {firstName}
          </h1>
          <p className="text-text-light mt-1">
            Niveau {getLevelLabel(user?.level || 'high_school')}
            {user?.field_of_study && ` — ${user.field_of_study}`}
          </p>
        </div>
        <Link href="/dashboard/import">
          <Button>
            <Plus className="w-4 h-4" />
            <span className="hidden sm:inline">Nouveau cours</span>
          </Button>
        </Link>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Cours importés',  value: stats?.courses_imported,  icon: Upload,   color: 'text-primary',   bg: 'bg-primary/10' },
          { label: 'BD créées',       value: stats?.comics_generated,  icon: BookOpen, color: 'text-secondary', bg: 'bg-secondary/10' },
          { label: 'Quiz complétés',  value: stats?.quizzes_completed, icon: Trophy,   color: 'text-accent',    bg: 'bg-accent/10' },
          {
            label: 'Score moyen',
            value: stats?.average_score != null ? `${stats.average_score}%` : '--',
            icon: Zap,
            color: 'text-cyan',
            bg: 'bg-cyan/10',
          },
        ].map((stat, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.07 }}
          >
            <Card className="h-full">
              <CardContent className="p-5">
                <div className={`w-10 h-10 rounded-xl ${stat.bg} flex items-center justify-center mb-3`}>
                  <stat.icon className={`w-5 h-5 ${stat.color}`} />
                </div>
                {loading ? (
                  <Skeleton className="h-7 w-14 mb-1" />
                ) : (
                  <p className="font-heading text-2xl font-bold text-navy">{stat.value ?? 0}</p>
                )}
                <p className="text-xs text-text-light mt-0.5">{stat.label}</p>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      {/* First-time CTA */}
      {!loading && stats?.courses_imported === 0 && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8 rounded-2xl overflow-hidden"
        >
          <div className="bg-gradient-sia p-6 sm:p-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div>
              <h2 className="font-heading text-xl sm:text-2xl font-semibold text-white mb-1">
                Importez votre premier cours
              </h2>
              <p className="text-white/75 text-sm">
                PDF ou texte brut, transformé en bande dessinée en quelques minutes.
              </p>
            </div>
            <Link href="/dashboard/import" className="flex-shrink-0">
              <Button variant="glass" size="lg">
                Commencer
                <ArrowRight className="w-4 h-4" />
              </Button>
            </Link>
          </div>
        </motion.div>
      )}

      {/* Recent courses */}
      <div className="flex items-center justify-between mb-4">
        <h2 className="font-heading text-xl font-semibold text-navy">Cours récents</h2>
        {courses.length > 0 && (
          <Link href="/dashboard/courses" className="text-sm text-primary hover:underline">
            Tout voir
          </Link>
        )}
      </div>

      {loading ? (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 3 }).map((_, i) => (
            <Skeleton key={i} className="h-40 rounded-2xl" />
          ))}
        </div>
      ) : recentCourses.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center">
            <BookOpen className="w-14 h-14 mx-auto text-gray-200 mb-4" />
            <p className="text-text-light">Aucun cours importé pour l'instant.</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {recentCourses.map((course, i) => {
            const meta = STATUS_META[course.status] || STATUS_META.pending;
            const isActive = !['completed', 'failed', 'pending'].includes(course.status);

            return (
              <motion.div
                key={course.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
              >
                <Link href={`/dashboard/courses/${course.id}`}>
                  <Card className="hover:shadow-md transition-all cursor-pointer hover:-translate-y-0.5 h-full flex flex-col">
                    <CardContent className="p-5 flex-1 flex flex-col">
                      <div className="flex items-start justify-between gap-2 mb-3">
                        <h3 className="font-semibold text-navy line-clamp-2 text-sm flex-1">
                          {course.title}
                        </h3>
                        <Badge variant={meta.variant as any} className="flex-shrink-0 text-xs">
                          {meta.label}
                        </Badge>
                      </div>

                      {isActive && (
                        <div className="mb-3">
                          <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden">
                            <motion.div
                              className="h-full bg-gradient-sia rounded-full"
                              initial={{ width: 0 }}
                              animate={{ width: `${course.pipeline_progress}%` }}
                              transition={{ duration: 0.6 }}
                            />
                          </div>
                          <p className="text-xs text-text-light mt-1">{course.pipeline_progress}%</p>
                        </div>
                      )}

                      <div className="mt-auto flex items-center gap-1.5 text-xs text-text-light">
                        <Clock className="w-3.5 h-3.5" />
                        {formatRelativeTime(course.created_at)}
                      </div>
                    </CardContent>
                  </Card>
                </Link>
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
}
