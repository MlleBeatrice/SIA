<?php

namespace App\Jobs;

use App\Events\PipelineProgressUpdated;
use App\Models\Course;
use App\Models\ProcessingJob;
use App\Services\Processing\PdfExtractorService;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;
use Illuminate\Support\Facades\Log;

class ExtractTextJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries   = 3;
    public int $timeout = 120;

    public function __construct(public Course $course) {}

    public function handle(PdfExtractorService $extractor): void
    {
        $job = $this->getProcessingJob('extraction');
        $job->markAsProcessing();

        $this->broadcast('processing', 10, 'Extraction du texte en cours...');

        try {
            if ($this->course->source_type === 'pdf' && $this->course->file_path) {
                $text = $extractor->extractFromR2($this->course->file_path);
            } else {
                $text = $this->course->raw_text ?? '';
            }

            if (empty(trim($text))) {
                throw new \RuntimeException('Le contenu du cours est vide.');
            }

            $this->course->update([
                'raw_text' => $text,
                'status'   => 'summarizing',
                'pipeline_progress' => 15,
            ]);

            $job->markAsDone('Texte extrait avec succès.');
            $this->broadcast('done', 15, 'Texte extrait avec succès.');

        } catch (\Throwable $e) {
            $this->handleFailure($job, $e);
            throw $e;
        }
    }

    public function failed(\Throwable $exception): void
    {
        $job = $this->getProcessingJob('extraction');
        $message = 'L\'extraction du texte a échoué. Vérifiez que votre PDF est lisible.';
        $job->markAsFailed($message);
        $this->course->updateStatus('failed', null, $message);
        $this->broadcast('failed', 0, $message);
    }

    private function getProcessingJob(string $step): ProcessingJob
    {
        return ProcessingJob::where('course_id', $this->course->id)
            ->where('step', $step)
            ->first() ?? ProcessingJob::create([
                'course_id' => $this->course->id,
                'user_id'   => $this->course->user_id,
                'step'      => $step,
                'status'    => 'processing',
            ]);
    }

    private function handleFailure(ProcessingJob $job, \Throwable $e): void
    {
        Log::error("ExtractTextJob failed", [
            'course_id' => $this->course->id,
            'error'     => $e->getMessage(),
        ]);
    }

    private function broadcast(string $status, int $progress, string $message): void
    {
        broadcast(new PipelineProgressUpdated(
            courseId:  $this->course->id,
            userId:    $this->course->user_id,
            step:      'extraction',
            stepLabel: 'Extraction du texte',
            progress:  $progress,
            status:    $status,
            message:   $message,
        ));
    }
}
