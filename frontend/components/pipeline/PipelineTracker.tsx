'use client';

import { useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { CheckCircle, Loader2, XCircle, Clock, AlertTriangle } from 'lucide-react';
import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';
import { usePipeline } from '@/lib/hooks';
import { cn } from '@/lib/utils';

interface PipelineTrackerProps {
  courseId: number;
  initialProgress?: number;
  onValidationRequired?: () => void;
  onComplete?: () => void;
}

const STEP_ORDER = [
  'extraction',
  'summarizing',
  'writing_story',
  'generating_scenes',
  'generating_images',
  'assembling_comic',
  'generating_quiz',
];

export default function PipelineTracker({
  courseId,
  initialProgress = 0,
  onValidationRequired,
  onComplete,
}: PipelineTrackerProps) {
  const { steps, progress, message, isComplete, isFailed, awaitingValidation } =
    usePipeline(courseId);

  useEffect(() => {
    if (isComplete) onComplete?.();
  }, [isComplete, onComplete]);

  useEffect(() => {
    if (awaitingValidation) onValidationRequired?.();
  }, [awaitingValidation, onValidationRequired]);

  const displayProgress = steps.length > 0 ? progress : initialProgress;

  return (
    <div className="space-y-6">
      {/* Overall progress */}
      <div>
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-navy">Progression</span>
          <span className="text-sm font-mono text-text-light">{displayProgress}%</span>
        </div>
        <Progress value={displayProgress} />
      </div>

      {/* Current message */}
      <AnimatePresence mode="wait">
        {message && (
          <motion.div
            key={message}
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -4 }}
            className={cn(
              'flex items-center gap-3 p-4 rounded-xl text-sm font-medium',
              isFailed
                ? 'bg-red-50 text-red-700 border border-red-200'
                : awaitingValidation
                ? 'bg-orange-50 text-orange-700 border border-orange-200'
                : isComplete
                ? 'bg-green-50 text-green-700 border border-green-200'
                : 'bg-primary/5 text-primary border border-primary/20'
            )}
          >
            {isFailed ? (
              <XCircle className="w-5 h-5 flex-shrink-0" />
            ) : awaitingValidation ? (
              <AlertTriangle className="w-5 h-5 flex-shrink-0" />
            ) : isComplete ? (
              <CheckCircle className="w-5 h-5 flex-shrink-0" />
            ) : (
              <Loader2 className="w-5 h-5 flex-shrink-0 animate-spin" />
            )}
            {message}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Step list */}
      {steps.length > 0 && (
        <div className="space-y-2">
          {STEP_ORDER.map((stepKey) => {
            const step = steps.find((s) => s.step === stepKey);
            if (!step) return null;

            return (
              <motion.div
                key={stepKey}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                className="flex items-center gap-3 py-2"
              >
                <StepIcon status={step.status} />
                <div className="flex-1">
                  <span
                    className={cn(
                      'text-sm',
                      step.status === 'done'
                        ? 'text-green-600 font-medium'
                        : step.status === 'processing'
                        ? 'text-primary font-medium'
                        : step.status === 'failed'
                        ? 'text-red-600'
                        : 'text-text-light'
                    )}
                  >
                    {step.step_label}
                  </span>
                </div>
                {step.status === 'processing' && (
                  <span className="text-xs text-text-light animate-pulse">En cours...</span>
                )}
                {step.status === 'done' && (
                  <span className="text-xs text-green-600">Terminé</span>
                )}
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
}

function StepIcon({ status }: { status: string }) {
  if (status === 'done') {
    return <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />;
  }
  if (status === 'processing') {
    return <Loader2 className="w-5 h-5 text-primary flex-shrink-0 animate-spin" />;
  }
  if (status === 'failed') {
    return <XCircle className="w-5 h-5 text-red-500 flex-shrink-0" />;
  }
  if (status === 'awaiting_validation') {
    return <AlertTriangle className="w-5 h-5 text-orange-500 flex-shrink-0" />;
  }
  return <Clock className="w-5 h-5 text-gray-300 flex-shrink-0" />;
}
