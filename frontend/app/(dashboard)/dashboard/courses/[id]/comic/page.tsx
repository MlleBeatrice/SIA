'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { motion, AnimatePresence } from 'framer-motion';
import {
  ArrowLeft, ArrowRight, ChevronLeft, ChevronRight,
  Download, BookOpen, Loader2,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { comicApi } from '@/lib/api';
import { cn } from '@/lib/utils';

interface Scene {
  id: number;
  scene_order: number;
  dialogue: string | null;
  emotion: string | null;
  setting: string | null;
  image_url: string | null;
  image_status: string;
}

interface ComicData {
  id: number;
  pdf_url: string;
  cover_url: string | null;
  total_pages: number;
  total_scenes: number;
}

export default function ComicReaderPage() {
  const { id } = useParams();
  const [comic, setComic] = useState<ComicData | null>(null);
  const [scenes, setScenes] = useState<Scene[]>([]);
  const [currentScene, setCurrentScene] = useState(0);
  const [loading, setLoading] = useState(true);
  const [direction, setDirection] = useState(1);

  useEffect(() => {
    comicApi.get(Number(id))
      .then((res) => {
        setComic(res.data.comic);
        setScenes(res.data.scenes);
      })
      .finally(() => setLoading(false));
  }, [id]);

  const goTo = (index: number) => {
    setDirection(index > currentScene ? 1 : -1);
    setCurrentScene(Math.max(0, Math.min(scenes.length - 1, index)));
  };

  const scene = scenes[currentScene];

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto space-y-4">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-[520px] rounded-2xl" />
        <div className="flex justify-center gap-4">
          <Skeleton className="h-10 w-24" />
          <Skeleton className="h-10 w-24" />
        </div>
      </div>
    );
  }

  if (!comic) {
    return (
      <div className="max-w-4xl mx-auto text-center py-20">
        <BookOpen className="w-16 h-16 mx-auto text-gray-300 mb-4" />
        <p className="text-text-light">La bande dessinée n'est pas encore disponible.</p>
        <Link href={`/dashboard/courses/${id}`} className="mt-4 inline-block">
          <Button variant="outline">Retour au cours</Button>
        </Link>
      </div>
    );
  }

  const slideVariants = {
    enter:  (d: number) => ({ x: d > 0 ? '100%' : '-100%', opacity: 0 }),
    center: { x: 0, opacity: 1 },
    exit:   (d: number) => ({ x: d > 0 ? '-100%' : '100%', opacity: 0 }),
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <Link
          href={`/dashboard/courses/${id}`}
          className="inline-flex items-center gap-2 text-text-light hover:text-primary transition"
        >
          <ArrowLeft className="w-4 h-4" />
          Retour au cours
        </Link>
        {comic.pdf_url && (
          <a href={comic.pdf_url} target="_blank" rel="noopener noreferrer">
            <Button variant="outline" size="sm">
              <Download className="w-4 h-4" />
              Télécharger le PDF
            </Button>
          </a>
        )}
      </div>

      {/* Comic viewer */}
      <div className="relative bg-midnight rounded-2xl overflow-hidden shadow-2xl">
        {/* Scene counter */}
        <div className="absolute top-4 right-4 z-10 glass text-white text-sm px-3 py-1 rounded-full">
          {currentScene + 1} / {scenes.length}
        </div>

        {/* Scene image */}
        <div className="relative h-[480px] md:h-[560px] overflow-hidden">
          <AnimatePresence mode="wait" custom={direction}>
            {scene && (
              <motion.div
                key={scene.id}
                custom={direction}
                variants={slideVariants}
                initial="enter"
                animate="center"
                exit="exit"
                transition={{ type: 'spring', stiffness: 260, damping: 30 }}
                className="absolute inset-0"
              >
                {scene.image_url ? (
                  <img
                    src={scene.image_url}
                    alt={`Scène ${scene.scene_order}`}
                    className="w-full h-full object-contain"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <Loader2 className="w-10 h-10 text-white/40 animate-spin" />
                  </div>
                )}
              </motion.div>
            )}
          </AnimatePresence>

          {/* Side navigation arrows */}
          <button
            onClick={() => goTo(currentScene - 1)}
            disabled={currentScene === 0}
            className={cn(
              'absolute left-4 top-1/2 -translate-y-1/2 z-10',
              'w-10 h-10 rounded-full glass text-white flex items-center justify-center',
              'transition hover:bg-white/20 disabled:opacity-30 disabled:cursor-not-allowed'
            )}
            aria-label="Scène précédente"
          >
            <ChevronLeft className="w-5 h-5" />
          </button>

          <button
            onClick={() => goTo(currentScene + 1)}
            disabled={currentScene === scenes.length - 1}
            className={cn(
              'absolute right-4 top-1/2 -translate-y-1/2 z-10',
              'w-10 h-10 rounded-full glass text-white flex items-center justify-center',
              'transition hover:bg-white/20 disabled:opacity-30 disabled:cursor-not-allowed'
            )}
            aria-label="Scène suivante"
          >
            <ChevronRight className="w-5 h-5" />
          </button>
        </div>

        {/* Dialogue / caption */}
        {scene?.dialogue && (
          <div className="bg-white border-t border-gray-100 p-4">
            <p className="text-sm text-navy italic leading-relaxed text-center">
              {scene.dialogue}
            </p>
          </div>
        )}
      </div>

      {/* Thumbnails strip */}
      <div className="mt-4 flex gap-2 overflow-x-auto pb-2 snap-x">
        {scenes.map((s, i) => (
          <button
            key={s.id}
            onClick={() => goTo(i)}
            className={cn(
              'flex-shrink-0 w-16 h-12 rounded-lg overflow-hidden border-2 transition snap-start',
              i === currentScene
                ? 'border-primary shadow-md'
                : 'border-transparent opacity-60 hover:opacity-100'
            )}
            aria-label={`Aller à la scène ${i + 1}`}
          >
            {s.image_url ? (
              <img src={s.image_url} alt="" className="w-full h-full object-cover" />
            ) : (
              <div className="w-full h-full bg-gray-200 flex items-center justify-center text-xs text-gray-400">
                {i + 1}
              </div>
            )}
          </button>
        ))}
      </div>

      {/* Bottom nav */}
      <div className="flex justify-between items-center mt-6">
        <Button
          variant="outline"
          onClick={() => goTo(currentScene - 1)}
          disabled={currentScene === 0}
        >
          <ArrowLeft className="w-4 h-4" />
          Précédent
        </Button>

        {currentScene === scenes.length - 1 ? (
          <Link href={`/dashboard/courses/${id}/quiz`}>
            <Button variant="gold">
              Passer le quiz
              <ArrowRight className="w-4 h-4" />
            </Button>
          </Link>
        ) : (
          <Button onClick={() => goTo(currentScene + 1)}>
            Suivant
            <ArrowRight className="w-4 h-4" />
          </Button>
        )}
      </div>
    </div>
  );
}
