'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import { Upload, BookOpen, Clock, Trash2, AlertCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { courseApi } from '@/lib/api';
import { formatRelativeTime, getLevelLabel, getStyleLabel } from '@/lib/utils';
import { cn } from '@/lib/utils';
import type { Course } from '@/lib/store';

const STATUS_META: Record<string, { label: string; variant: any; dot: string }> = {
  pending:             { label: 'En attente',    variant: 'outline',     dot: 'bg-gray-400' },
  extracting:          { label: 'Extraction',    variant: 'secondary',   dot: 'bg-orange-300 animate-pulse' },
  summarizing:         { label: 'Résumé',        variant: 'secondary',   dot: 'bg-orange-300 animate-pulse' },
  writing_story:       { label: 'Histoire',      variant: 'secondary',   dot: 'bg-orange-400 animate-pulse' },
  awaiting_validation: { label: 'Validation',    variant: 'warning',     dot: 'bg-orange-500' },
  generating_scenes:   { label: 'Scènes',        variant: 'secondary',   dot: 'bg-orange-500 animate-pulse' },
  generating_images:   { label: 'Illustrations', variant: 'secondary',   dot: 'bg-orange-500 animate-pulse' },
  assembling_comic:    { label: 'Assemblage',    variant: 'secondary',   dot: 'bg-orange-600 animate-pulse' },
  generating_quiz:     { label: 'Quiz',          variant: 'secondary',   dot: 'bg-orange-600 animate-pulse' },
  completed:           { label: 'Terminé',       variant: 'success',     dot: 'bg-green-500' },
  failed:              { label: 'Échec',         variant: 'destructive', dot: 'bg-red-500' },
};

export default function CoursesPage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState<{ last_page: number; total: number } | null>(null);
  const [deleting, setDeleting] = useState<number | null>(null);

  const load = async (p = 1) => {
    setLoading(true);
    try {
      const res = await courseApi.list(p);
      setCourses(res.data.data);
      setMeta({ last_page: res.data.last_page, total: res.data.total });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(page); }, [page]);

  const handleDelete = async (courseId: number) => {
    if (!confirm('Supprimer ce cours ? Cette action est irréversible.')) return;
    setDeleting(courseId);
    try {
      await courseApi.delete(courseId);
      setCourses((prev) => prev.filter((c) => c.id !== courseId));
    } finally {
      setDeleting(null);
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="font-heading text-3xl font-bold text-navy">Mes cours</h1>
          {meta && (
            <p className="text-text-light mt-1">{meta.total} cours au total</p>
          )}
        </div>
        <Link href="/dashboard/import">
          <Button>
            <Upload className="w-4 h-4" />
            Importer un cours
          </Button>
        </Link>
      </div>

      {loading ? (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-48 rounded-2xl" />
          ))}
        </div>
      ) : courses.length === 0 ? (
        <div className="text-center py-20">
          <BookOpen className="w-16 h-16 mx-auto text-gray-200 mb-4" />
          <h2 className="font-heading text-xl font-semibold text-navy mb-2">
            Aucun cours importé
          </h2>
          <p className="text-text-light mb-6">
            Importez votre premier cours pour le transformer en bande dessinée.
          </p>
          <Link href="/dashboard/import">
            <Button>
              <Upload className="w-4 h-4" />
              Importer un cours
            </Button>
          </Link>
        </div>
      ) : (
        <>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {courses.map((course, i) => {
              const meta = STATUS_META[course.status] || STATUS_META.pending;
              return (
                <motion.div
                  key={course.id}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.04 }}
                >
                  <Card className="hover:shadow-md transition-shadow group h-full flex flex-col">
                    {/* Cover image */}
                    <div className="h-36 bg-gradient-sia rounded-t-xl overflow-hidden flex-shrink-0">
                      {course.comic?.cover_url ? (
                        <img
                          src={course.comic.cover_url}
                          alt=""
                          className="w-full h-full object-cover"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center">
                          <BookOpen className="w-10 h-10 text-white/40" />
                        </div>
                      )}
                    </div>

                    <CardContent className="p-4 flex-1 flex flex-col">
                      <div className="flex items-start justify-between gap-2 mb-2">
                        <h3 className="font-semibold text-navy line-clamp-2 text-sm flex-1">
                          {course.title}
                        </h3>
                        <button
                          onClick={(e) => { e.preventDefault(); handleDelete(course.id); }}
                          disabled={deleting === course.id}
                          className="opacity-0 group-hover:opacity-100 transition text-text-light hover:text-red-500 flex-shrink-0"
                          aria-label="Supprimer"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>

                      {/* Status */}
                      <div className="flex items-center gap-2 mb-3">
                        <span className={cn('w-2 h-2 rounded-full flex-shrink-0', meta.dot)} />
                        <span className="text-xs text-text-light">{meta.label}</span>
                      </div>

                      {/* Progress bar */}
                      {!['completed', 'failed', 'pending'].includes(course.status) && (
                        <div className="h-1 bg-gray-100 rounded-full overflow-hidden mb-3">
                          <div
                            className="h-full bg-gradient-sia rounded-full transition-all duration-500"
                            style={{ width: `${course.pipeline_progress}%` }}
                          />
                        </div>
                      )}

                      {/* Meta info */}
                      <div className="mt-auto flex items-center justify-between text-xs text-text-light">
                        <span>{getLevelLabel(course.level)}</span>
                        <span className="flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {formatRelativeTime(course.created_at)}
                        </span>
                      </div>

                      {/* Action */}
                      <Link
                        href={`/dashboard/courses/${course.id}`}
                        className="mt-3 block"
                      >
                        <Button
                          variant="outline"
                          size="sm"
                          className="w-full"
                        >
                          {course.status === 'completed' ? 'Lire la BD' :
                           course.status === 'awaiting_validation' ? 'Valider l\'histoire' :
                           course.status === 'failed' ? 'Voir l\'erreur' :
                           'Voir la progression'}
                        </Button>
                      </Link>
                    </CardContent>
                  </Card>
                </motion.div>
              );
            })}
          </div>

          {/* Pagination */}
          {meta && meta.last_page > 1 && (
            <div className="flex justify-center gap-2 mt-8">
              <Button
                variant="outline"
                size="sm"
                disabled={page === 1}
                onClick={() => setPage((p) => p - 1)}
              >
                Précédent
              </Button>
              <span className="flex items-center text-sm text-text-light px-3">
                {page} / {meta.last_page}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={page === meta.last_page}
                onClick={() => setPage((p) => p + 1)}
              >
                Suivant
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
