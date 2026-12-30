'use client';

import { useState, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload, FileText, X, Loader2, AlertCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { courseApi } from '@/lib/api';
import { cn } from '@/lib/utils';

type SourceType = 'pdf' | 'text';

export default function ImportPage() {
  const router = useRouter();
  const fileRef = useRef<HTMLInputElement>(null);

  const [sourceType, setSourceType] = useState<SourceType>('pdf');
  const [title, setTitle] = useState('');
  const [text, setText] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const dropped = e.dataTransfer.files[0];
    if (dropped?.type === 'application/pdf') {
      setFile(dropped);
      if (!title) setTitle(dropped.name.replace('.pdf', ''));
    } else {
      setError('Seuls les fichiers PDF sont acceptés.');
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0];
    if (!selected) return;
    if (selected.size > 10 * 1024 * 1024) {
      setError('Le fichier dépasse la limite de 10 Mo.');
      return;
    }
    setFile(selected);
    if (!title) setTitle(selected.name.replace('.pdf', ''));
    setError('');
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!title.trim()) { setError('Le titre est requis.'); return; }
    if (sourceType === 'pdf' && !file) { setError('Veuillez sélectionner un fichier PDF.'); return; }
    if (sourceType === 'text' && text.trim().length < 100) {
      setError('Le texte doit contenir au moins 100 caractères.');
      return;
    }

    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('title', title.trim());
      formData.append('source_type', sourceType);
      if (sourceType === 'pdf' && file) formData.append('file', file);
      if (sourceType === 'text') formData.append('text', text);

      const res = await courseApi.create(formData);
      router.push(`/dashboard/courses/${res.data.course.id}`);
    } catch (err: any) {
      setError(
        err.response?.data?.message ||
        err.response?.data?.errors?.file?.[0] ||
        'L\'importation a échoué. Veuillez réessayer.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="font-heading text-3xl font-bold text-navy mb-2">
          Importer un cours
        </h1>
        <p className="text-text-light">
          PDF ou texte brut — votre cours sera transformé en bande dessinée.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Title */}
        <div>
          <Label htmlFor="title">Titre du cours</Label>
          <Input
            id="title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="ex : La photosynthèse, La Révolution française..."
            className="mt-1"
          />
        </div>

        {/* Source type toggle */}
        <div className="flex rounded-xl border border-border overflow-hidden">
          {(['pdf', 'text'] as SourceType[]).map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => { setSourceType(t); setError(''); }}
              className={cn(
                'flex-1 py-3 text-sm font-medium transition-colors',
                sourceType === t
                  ? 'bg-gradient-sia text-white'
                  : 'bg-white text-text-light hover:bg-surface'
              )}
            >
              {t === 'pdf' ? 'Fichier PDF' : 'Texte brut'}
            </button>
          ))}
        </div>

        <AnimatePresence mode="wait">
          {sourceType === 'pdf' ? (
            <motion.div
              key="pdf"
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
            >
              {/* Drop zone */}
              {!file ? (
                <div
                  onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                  onDragLeave={() => setDragOver(false)}
                  onDrop={handleDrop}
                  onClick={() => fileRef.current?.click()}
                  className={cn(
                    'relative border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-all',
                    dragOver
                      ? 'border-primary bg-primary/5 scale-[1.01]'
                      : 'border-border hover:border-primary/50 hover:bg-surface'
                  )}
                >
                  <Upload className="w-12 h-12 text-text-light mx-auto mb-4" />
                  <p className="font-medium text-navy mb-1">
                    Glissez votre PDF ici ou cliquez pour parcourir
                  </p>
                  <p className="text-sm text-text-light">PDF uniquement, 10 Mo maximum</p>
                  <input
                    ref={fileRef}
                    type="file"
                    accept="application/pdf"
                    className="hidden"
                    onChange={handleFileSelect}
                  />
                </div>
              ) : (
                <div className="flex items-center gap-4 p-4 rounded-xl border border-border bg-green-50">
                  <FileText className="w-8 h-8 text-green-600 flex-shrink-0" />
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-navy truncate">{file.name}</p>
                    <p className="text-xs text-text-light">
                      {(file.size / 1024 / 1024).toFixed(2)} Mo
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setFile(null)}
                    className="text-text-light hover:text-red-500 transition"
                    aria-label="Supprimer le fichier"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>
              )}
            </motion.div>
          ) : (
            <motion.div
              key="text"
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
            >
              <div>
                <Label htmlFor="text">Contenu du cours</Label>
                <textarea
                  id="text"
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  placeholder="Collez ici le texte complet de votre cours..."
                  rows={12}
                  className="mt-1 w-full rounded-lg border border-border p-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary resize-y transition"
                />
                <p className="text-xs text-text-light mt-1">
                  {text.length} caractères
                  {text.length < 100 && text.length > 0 && (
                    <span className="text-orange-500"> (minimum 100)</span>
                  )}
                </p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {error && (
          <div className="flex items-start gap-2 p-3 rounded-lg bg-red-50 border border-red-200 text-red-600 text-sm">
            <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
            {error}
          </div>
        )}

        <Button type="submit" size="lg" className="w-full" disabled={loading}>
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Importation en cours...
            </>
          ) : (
            <>
              <Upload className="w-4 h-4" />
              Lancer la transformation
            </>
          )}
        </Button>
      </form>
    </div>
  );
}
