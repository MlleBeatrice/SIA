<?php

namespace App\Jobs;

use App\Events\PipelineProgressUpdated;
use App\Models\Course;
use App\Models\ProcessingJob;
use App\Models\Summary;
use App\Services\AI\AiProviderService;
use App\Services\AI\PromptBuilderService;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;

class GenerateSummaryJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries   = 3;
    public int $timeout = 180;

    public function __construct(public Course $course) {}

    public function handle(AiProviderService $ai, PromptBuilderService $promptBuilder): void
    {
        $job = ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'summarizing')->first();
        $job?->markAsProcessing();

        $this->broadcast('processing', 20, 'Génération du résumé en cours...');

        $user   = $this->course->user;
        $prompt = $promptBuilder->buildSummaryPrompt($this->course->raw_text, $user);

        $summaryText = $ai->generate($prompt);

        Summary::updateOrCreate(
            ['course_id' => $this->course->id],
            ['content' => $summaryText, 'model_used' => config('services.groq.model')]
        );

        $this->course->updateStatus('writing_story', 25);
        $job?->markAsDone('Résumé généré.');
        $this->broadcast('done', 25, 'Résumé généré avec succès.');
    }

    public function failed(\Throwable $exception): void
    {
        $message = 'La génération du résumé a échoué. Veuillez réessayer.';
        ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'summarizing')->first()?->markAsFailed($message);
        $this->course->updateStatus('failed', null, $message);
        $this->broadcast('failed', 0, $message);
    }

    private function broadcast(string $status, int $progress, string $message): void
    {
        broadcast(new PipelineProgressUpdated(
            courseId:  $this->course->id,
            userId:    $this->course->user_id,
            step:      'summarizing',
            stepLabel: 'Génération du résumé',
            progress:  $progress,
            status:    $status,
            message:   $message,
        ));
    }
}
