'use client';

import { useEffect, useState, useCallback } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { motion } from 'framer-motion';
import { ArrowLeft, BookOpen, Edit3, CheckCircle, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import PipelineTracker from '@/components/pipeline/PipelineTracker';
import { courseApi } from '@/lib/api';
import type { Course } from '@/lib/store';

interface CourseDetail extends Course {
  story?: { content: string; validated_content: string | null; is_validated: boolean };
  comic?: { id: number; cover_url: string | null; pdf_url: string; status: string };
  quiz?: { id: number; total_questions: number };
}

export default function CourseDetailPage() {
  const { id } = useParams();
  const router = useRouter();
  const [course, setCourse] = useState<CourseDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [storyContent, setStoryContent] = useState('');
  const [editingStory, setEditingStory] = useState(false);
  const [validating, setValidating] = useState(false);

  const load = useCallback(async () => {
    try {
      const res = await courseApi.get(Number(id));
      const c = res.data.course;
      setCourse(c);
      setStoryContent(c.story?.validated_content || c.story?.content || '');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => { load(); }, [load]);

  const handleValidateStory = async () => {
    if (!storyContent.trim()) return;
    setValidating(true);
    try {
      await courseApi.validateStory(Number(id), storyContent);
      setEditingStory(false);
      await load();
    } finally {
      setValidating(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto space-y-6">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-48 rounded-2xl" />
        <Skeleton className="h-64 rounded-2xl" />
      </div>
    );
  }

  if (!course) return null;

  const isProcessing = !['completed', 'failed', 'awaiting_validation', 'pending'].includes(course.status);
  const isAwaitingValidation = course.status === 'awaiting_validation';
  const isCompleted = course.status === 'completed';

  return (
    <div className="max-w-3xl mx-auto">
      {/* Back */}
      <Link
        href="/dashboard/courses"
        className="inline-flex items-center gap-2 text-text-light hover:text-primary transition mb-6"
      >
        <ArrowLeft className="w-4 h-4" />
        Mes cours
      </Link>

      {/* Header */}
      <div className="flex items-start justify-between gap-4 mb-6">
        <div>
          <h1 className="font-heading text-2xl font-bold text-navy">{course.title}</h1>
          <p className="text-text-light text-sm mt-1">
            Niveau {course.level} — Style {course.preferred_comic_style}
          </p>
        </div>
        <Badge
          variant={
            isCompleted ? 'success' :
            course.status === 'failed' ? 'destructive' :
            isAwaitingValidation ? 'warning' : 'secondary'
          }
        >
          {isCompleted ? 'Terminé' :
           course.status === 'failed' ? 'Échec' :
           isAwaitingValidation ? 'Votre validation requise' :
           'En cours'}
        </Badge>
      </div>

      {/* Pipeline tracker */}
      {(isProcessing || isAwaitingValidation || course.status === 'failed') && (
        <Card className="mb-6">
          <CardHeader>
            <CardTitle className="text-lg">Progression de la génération</CardTitle>
          </CardHeader>
          <CardContent>
            <PipelineTracker
              courseId={Number(id)}
              initialProgress={course.pipeline_progress}
              onValidationRequired={load}
              onComplete={load}
            />
          </CardContent>
        </Card>
      )}

      {/* Story validation */}
      {isAwaitingValidation && course.story && (
        <Card className="mb-6 border-orange-200 bg-orange-50/50">
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <Edit3 className="w-5 h-5 text-orange-600" />
              Validez l'histoire générée
            </CardTitle>
            <p className="text-sm text-text-light">
              Relisez l'histoire. Vous pouvez la modifier avant de lancer la création de la bande dessinée.
            </p>
          </CardHeader>
          <CardContent>
            {editingStory ? (
              <div className="space-y-3">
                <textarea
                  value={storyContent}
                  onChange={(e) => setStoryContent(e.target.value)}
                  rows={16}
                  className="w-full rounded-xl border border-border p-4 text-sm leading-relaxed focus:outline-none focus:ring-2 focus:ring-primary resize-y"
                />
                <div className="flex gap-3">
                  <Button onClick={handleValidateStory} disabled={validating}>
                    {validating ? 'Validation...' : (
                      <><CheckCircle className="w-4 h-4" /> Valider et créer la BD</>
                    )}
                  </Button>
                  <Button variant="outline" onClick={() => setEditingStory(false)}>
                    Annuler les modifications
                  </Button>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="bg-white rounded-xl p-5 border border-border prose prose-sm max-w-none leading-relaxed">
                  {storyContent.split('\n').map((p, i) =>
                    p.trim() ? <p key={i}>{p}</p> : <br key={i} />
                  )}
                </div>
                <div className="flex gap-3">
                  <Button onClick={handleValidateStory} disabled={validating}>
                    {validating ? 'Validation...' : (
                      <><CheckCircle className="w-4 h-4" /> Valider l'histoire</>
                    )}
                  </Button>
                  <Button variant="outline" onClick={() => setEditingStory(true)}>
                    <Edit3 className="w-4 h-4" /> Modifier l'histoire
                  </Button>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Completed actions */}
      {isCompleted && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid sm:grid-cols-2 gap-4"
        >
          {course.comic?.status === 'completed' && (
            <Link href={`/dashboard/courses/${id}/comic`}>
              <Card className="hover:shadow-md transition-shadow cursor-pointer border-primary/20 bg-primary/5 h-full">
                <CardContent className="p-6 flex items-center gap-4">
                  <div className="w-12 h-12 rounded-xl bg-gradient-sia flex items-center justify-center flex-shrink-0">
                    <BookOpen className="w-6 h-6 text-white" />
                  </div>
                  <div>
                    <p className="font-semibold text-navy">Lire la bande dessinée</p>
                    <p className="text-sm text-text-light">Votre cours en images</p>
                  </div>
                </CardContent>
              </Card>
            </Link>
          )}

          {course.quiz && (
            <Link href={`/dashboard/courses/${id}/quiz`}>
              <Card className="hover:shadow-md transition-shadow cursor-pointer h-full">
                <CardContent className="p-6 flex items-center gap-4">
                  <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-accent to-secondary flex items-center justify-center flex-shrink-0">
                    <CheckCircle className="w-6 h-6 text-white" />
                  </div>
                  <div>
                    <p className="font-semibold text-navy">Passer le quiz</p>
                    <p className="text-sm text-text-light">
                      {course.quiz.total_questions} questions
                    </p>
                  </div>
                </CardContent>
              </Card>
            </Link>
          )}
        </motion.div>
      )}

      {/* Failed state */}
      {course.status === 'failed' && (
        <Card className="border-red-200 bg-red-50/50">
          <CardContent className="p-6 flex items-start gap-4">
            <div>
              <p className="font-medium text-red-700 mb-1">La génération a rencontré une erreur</p>
              <p className="text-sm text-red-600">
                {course.error_message || 'Une erreur inattendue s\'est produite.'}
              </p>
              <Button
                variant="outline"
                size="sm"
                className="mt-3 border-red-300 text-red-600 hover:bg-red-50"
                onClick={load}
              >
                <RefreshCw className="w-4 h-4" /> Réessayer
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
