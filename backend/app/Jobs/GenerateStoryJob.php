<?php

namespace App\Jobs;

use App\Events\PipelineProgressUpdated;
use App\Models\Course;
use App\Models\ProcessingJob;
use App\Models\Story;
use App\Services\AI\AiProviderService;
use App\Services\AI\PromptBuilderService;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;

class GenerateStoryJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries   = 3;
    public int $timeout = 240;

    public function __construct(public Course $course) {}

    public function handle(AiProviderService $ai, PromptBuilderService $promptBuilder): void
    {
        $job = ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'writing_story')->first();
        $job?->markAsProcessing();

        $this->broadcast('processing', 35, 'Écriture de l\'histoire pédagogique...');

        $user    = $this->course->user;
        $summary = $this->course->summary?->content ?? $this->course->raw_text;

        $prompt = $promptBuilder->buildStoryPrompt($summary, $user);
        $storyText = $ai->generate($prompt, maxTokens: 6000);

        Story::updateOrCreate(
            ['course_id' => $this->course->id],
            [
                'content'    => $storyText,
                'model_used' => config('services.groq.model'),
            ]
        );

        // Pipeline pauses here waiting for user validation
        $this->course->updateStatus('awaiting_validation', 40);
        $job?->markAsDone('Histoire générée, en attente de validation.');

        $this->broadcast('awaiting_validation', 40, 'Histoire générée. Relisez et validez avant de continuer.');
    }

    public function failed(\Throwable $exception): void
    {
        $message = 'La rédaction de l\'histoire a échoué. Veuillez réessayer.';
        ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'writing_story')->first()?->markAsFailed($message);
        $this->course->updateStatus('failed', null, $message);
        $this->broadcast('failed', 0, $message);
    }

    private function broadcast(string $status, int $progress, string $message): void
    {
        broadcast(new PipelineProgressUpdated(
            courseId:  $this->course->id,
            userId:    $this->course->user_id,
            step:      'writing_story',
            stepLabel: 'Écriture de l\'histoire',
            progress:  $progress,
            status:    $status,
            message:   $message,
        ));
    }
}
