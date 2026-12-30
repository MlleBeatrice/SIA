'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { motion, AnimatePresence } from 'framer-motion';
import {
  ArrowLeft, ArrowRight, CheckCircle, XCircle,
  Trophy, Star, Loader2,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Skeleton } from '@/components/ui/skeleton';
import { quizApi, courseApi } from '@/lib/api';
import { cn } from '@/lib/utils';
import { useToast } from '@/components/ui/toast';

interface Question {
  id: number;
  question_order: number;
  question: string;
  choices: { label: string; text: string }[];
  correct_answer: string;
  explanation: string | null;
  user_answer?: string;
}

interface QuizData {
  id: number;
  title: string;
  total_questions: number;
  difficulty: string;
  questions: Question[];
}

type Phase = 'loading' | 'quiz' | 'results';

export default function QuizPage() {
  const { id } = useParams();
  const { toast } = useToast();

  const [quiz, setQuiz] = useState<QuizData | null>(null);
  const [phase, setPhase] = useState<Phase>('loading');
  const [currentQ, setCurrentQ] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [results, setResults] = useState<any>(null);
  const [startTime] = useState(Date.now());
  const [submitting, setSubmitting] = useState(false);
  const [feedbackRating, setFeedbackRating] = useState(0);
  const [feedbackSent, setFeedbackSent] = useState(false);

  useEffect(() => {
    quizApi.get(Number(id))
      .then((res) => {
        setQuiz(res.data.quiz);
        setPhase('quiz');
      });
  }, [id]);

  const question = quiz?.questions[currentQ];
  const progress = quiz ? ((currentQ + 1) / quiz.questions.length) * 100 : 0;
  const isAnswered = question ? !!answers[question.id] : false;
  const isLast = quiz ? currentQ === quiz.questions.length - 1 : false;

  const selectAnswer = (label: string) => {
    if (!question || isAnswered) return;
    setAnswers((prev) => ({ ...prev, [question.id]: label }));
  };

  const handleSubmit = async () => {
    if (!quiz) return;
    setSubmitting(true);
    try {
      const duration = Math.round((Date.now() - startTime) / 1000);
      const payload = {
        answers: quiz.questions.map((q) => ({
          question_id: q.id,
          chosen: answers[q.id] || '',
        })),
        duration_seconds: duration,
      };
      const res = await quizApi.submit(quiz.id, payload);
      setResults(res.data);
      setPhase('results');
    } catch {
      toast({ type: 'error', title: 'Soumission échouée', description: 'Veuillez réessayer.' });
    } finally {
      setSubmitting(false);
    }
  };

  const sendFeedback = async (rating: number) => {
    setFeedbackRating(rating);
    try {
      await courseApi.submitFeedback(Number(id), { rating });
      setFeedbackSent(true);
      toast({ type: 'success', title: 'Merci pour votre retour.' });
    } catch {}
  };

  if (phase === 'loading') {
    return (
      <div className="max-w-2xl mx-auto space-y-4">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-64 rounded-2xl" />
      </div>
    );
  }

  if (phase === 'results' && results) {
    const pct = results.percentage;
    const passed = pct >= 60;

    return (
      <div className="max-w-2xl mx-auto">
        <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }}>
          <Card className="mb-6 overflow-hidden">
            <div className={cn('p-8 text-center', passed ? 'bg-green-50' : 'bg-amber-50')}>
              <div className="flex justify-center mb-4">
                {passed ? (
                  <Trophy className="w-16 h-16 text-green-500" />
                ) : (
                  <CheckCircle className="w-16 h-16 text-amber-500" />
                )}
              </div>
              <h2 className="font-heading text-3xl font-bold text-navy mb-2">
                {passed ? 'Excellent travail.' : 'Bonne tentative.'}
              </h2>
              <p className="text-6xl font-heading font-bold bg-gradient-sia bg-clip-text text-transparent my-4">
                {pct}%
              </p>
              <p className="text-text-light">
                {results.score} bonne{results.score > 1 ? 's' : ''} réponse{results.score > 1 ? 's' : ''} sur {results.total}
              </p>
            </div>

            {/* Feedback */}
            {!feedbackSent && (
              <div className="p-6 border-t border-border text-center">
                <p className="text-sm font-medium text-navy mb-3">
                  Comment évaluez-vous cette bande dessinée pédagogique ?
                </p>
                <div className="flex justify-center gap-2">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      onClick={() => sendFeedback(star)}
                      className="transition hover:scale-110 active:scale-95"
                      aria-label={`${star} étoile${star > 1 ? 's' : ''}`}
                    >
                      <Star
                        className={cn(
                          'w-8 h-8',
                          star <= feedbackRating ? 'fill-amber-400 text-amber-400' : 'text-gray-300'
                        )}
                      />
                    </button>
                  ))}
                </div>
              </div>
            )}
          </Card>

          {/* Answer review */}
          <h3 className="font-heading text-lg font-semibold text-navy mb-4">
            Révision des réponses
          </h3>
          <div className="space-y-4 mb-8">
            {results.questions.map((q: any, i: number) => {
              const isCorrect = q.user_answer === q.correct_answer;
              return (
                <Card key={q.id} className={cn('border', isCorrect ? 'border-green-200' : 'border-red-200')}>
                  <CardContent className="p-5">
                    <div className="flex items-start gap-3">
                      {isCorrect ? (
                        <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0 mt-0.5" />
                      ) : (
                        <XCircle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
                      )}
                      <div className="flex-1">
                        <p className="font-medium text-navy text-sm mb-3">
                          {i + 1}. {q.question}
                        </p>
                        <div className="space-y-1.5">
                          {q.choices.map((c: any) => (
                            <div
                              key={c.label}
                              className={cn(
                                'flex items-center gap-2 px-3 py-2 rounded-lg text-sm',
                                c.label === q.correct_answer
                                  ? 'bg-green-100 text-green-800 font-medium'
                                  : c.label === q.user_answer && !isCorrect
                                  ? 'bg-red-100 text-red-700'
                                  : 'bg-gray-50 text-text-light'
                              )}
                            >
                              <span className="font-mono font-bold text-xs w-5">{c.label}</span>
                              {c.text}
                            </div>
                          ))}
                        </div>
                        {q.explanation && (
                          <p className="mt-3 text-xs text-text-light bg-surface rounded-lg p-3 leading-relaxed">
                            {q.explanation}
                          </p>
                        )}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>

          <div className="flex gap-3">
            <Link href={`/dashboard/courses/${id}/comic`} className="flex-1">
              <Button variant="outline" className="w-full">Relire la BD</Button>
            </Link>
            <Link href="/dashboard" className="flex-1">
              <Button className="w-full">Retour au tableau de bord</Button>
            </Link>
          </div>
        </motion.div>
      </div>
    );
  }

  if (!question) return null;

  return (
    <div className="max-w-2xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <Link
          href={`/dashboard/courses/${id}`}
          className="inline-flex items-center gap-2 text-text-light hover:text-primary transition"
        >
          <ArrowLeft className="w-4 h-4" />
          Retour
        </Link>
        <span className="text-sm text-text-light font-mono">
          {currentQ + 1} / {quiz?.questions.length}
        </span>
      </div>

      {/* Progress */}
      <Progress value={progress} className="mb-8" />

      {/* Question */}
      <AnimatePresence mode="wait">
        <motion.div
          key={currentQ}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -20 }}
          transition={{ duration: 0.25 }}
        >
          <Card className="mb-6">
            <CardHeader>
              <CardTitle className="text-lg leading-relaxed text-navy">
                {question.question}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {question.choices.map((choice) => {
                const selected = answers[question.id] === choice.label;
                const isCorrectChoice = isAnswered && choice.label === question.correct_answer;
                const isWrong = isAnswered && selected && choice.label !== question.correct_answer;

                return (
                  <button
                    key={choice.label}
                    onClick={() => selectAnswer(choice.label)}
                    disabled={isAnswered}
                    className={cn(
                      'w-full flex items-center gap-4 p-4 rounded-xl border text-left transition-all',
                      'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary',
                      isCorrectChoice
                        ? 'border-green-500 bg-green-50 text-green-800'
                        : isWrong
                        ? 'border-red-400 bg-red-50 text-red-700'
                        : selected
                        ? 'border-primary bg-primary/5 text-primary'
                        : isAnswered
                        ? 'border-border bg-gray-50 text-text-light cursor-default'
                        : 'border-border hover:border-primary/50 hover:bg-surface active:scale-[0.99]'
                    )}
                  >
                    <span
                      className={cn(
                        'w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold flex-shrink-0',
                        isCorrectChoice
                          ? 'bg-green-500 text-white'
                          : isWrong
                          ? 'bg-red-500 text-white'
                          : selected
                          ? 'bg-primary text-white'
                          : 'bg-surface text-text-light'
                      )}
                    >
                      {choice.label}
                    </span>
                    <span className="text-sm leading-relaxed">{choice.text}</span>

                    {isCorrectChoice && <CheckCircle className="w-5 h-5 text-green-500 ml-auto flex-shrink-0" />}
                    {isWrong && <XCircle className="w-5 h-5 text-red-500 ml-auto flex-shrink-0" />}
                  </button>
                );
              })}

              {/* Explanation after answer */}
              <AnimatePresence>
                {isAnswered && question.explanation && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    className="p-4 rounded-xl bg-surface border border-border text-sm text-text-light leading-relaxed"
                  >
                    {question.explanation}
                  </motion.div>
                )}
              </AnimatePresence>
            </CardContent>
          </Card>
        </motion.div>
      </AnimatePresence>

      {/* Navigation */}
      <div className="flex justify-between">
        <Button
          variant="outline"
          onClick={() => setCurrentQ((q) => Math.max(0, q - 1))}
          disabled={currentQ === 0}
        >
          <ArrowLeft className="w-4 h-4" /> Précédent
        </Button>

        {isLast ? (
          <Button
            onClick={handleSubmit}
            disabled={!isAnswered || submitting}
          >
            {submitting ? (
              <><Loader2 className="w-4 h-4 animate-spin" /> Soumission...</>
            ) : (
              <>Terminer le quiz <Trophy className="w-4 h-4" /></>
            )}
          </Button>
        ) : (
          <Button
            onClick={() => setCurrentQ((q) => q + 1)}
            disabled={!isAnswered}
          >
            Suivant <ArrowRight className="w-4 h-4" />
          </Button>
        )}
      </div>
    </div>
  );
}
