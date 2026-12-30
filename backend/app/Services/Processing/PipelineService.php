<?php

namespace App\Services\Processing;

use App\Events\PipelineProgressUpdated;
use App\Models\Course;
use App\Models\ProcessingJob;
use App\Jobs\ExtractTextJob;
use App\Jobs\GenerateSummaryJob;
use App\Jobs\GenerateStoryJob;
use App\Jobs\GenerateScenesJob;
use App\Jobs\GenerateImagesJob;
use App\Jobs\AssembleComicJob;
use App\Jobs\GenerateQuizJob;
use Illuminate\Support\Facades\Bus;
use Illuminate\Support\Facades\Log;

/**
 * PipelineService
 *
 * Orchestrates the full course-to-comic pipeline.
 * Each step is a separate Laravel queue job with state persistence.
 * Progress is broadcast in real time via Laravel Reverb.
 */
class PipelineService
{
    /**
     * Pipeline steps with their progress milestones (0-100).
     */
    public const STEPS = [
        'extraction'        => ['label' => 'Extraction du texte',           'progress' => 10],
        'summarizing'       => ['label' => 'Génération du résumé',           'progress' => 20],
        'writing_story'     => ['label' => 'Écriture de l\'histoire',        'progress' => 35],
        'generating_scenes' => ['label' => 'Découpage en scènes',            'progress' => 50],
        'generating_images' => ['label' => 'Création des illustrations',     'progress' => 75],
        'assembling_comic'  => ['label' => 'Assemblage de la bande dessinée','progress' => 90],
        'generating_quiz'   => ['label' => 'Génération du quiz',             'progress' => 100],
    ];

    /**
     * Start the full pipeline for a course.
     * Dispatches jobs as a sequential chain with error handling.
     */
    public function start(Course $course): void
    {
        // Create processing job records for each step
        foreach (self::STEPS as $step => $info) {
            ProcessingJob::create([
                'course_id'    => $course->id,
                'user_id'      => $course->user_id,
                'step'         => $step,
                'status'       => 'pending',
                'attempt'      => 1,
                'max_attempts' => config('ai.retry.max_attempts', 3),
                'message'      => "En attente : {$info['label']}",
            ]);
        }

        $course->updateStatus('extracting', 5);
        $this->broadcastProgress($course, 'extraction', 5, 'pending');

        // Chain jobs sequentially (each passes control to the next on success)
        Bus::chain([
            new ExtractTextJob($course),
            new GenerateSummaryJob($course),
            new GenerateStoryJob($course),
            // GenerateScenesJob waits for user validation — it will be dispatched
            // by the API endpoint when the user validates/submits the story.
        ])
        ->catch(function (\Throwable $e) use ($course) {
            $this->handlePipelineFailure($course, $e);
        })
        ->dispatch();
    }

    /**
     * Continue pipeline after user validates the story.
     * Called from CourseController@validateStory.
     */
    public function continueAfterValidation(Course $course): void
    {
        $course->updateStatus('generating_scenes', 50);

        Bus::chain([
            new GenerateScenesJob($course),
            new GenerateImagesJob($course),
            new AssembleComicJob($course),
            new GenerateQuizJob($course),
        ])
        ->catch(function (\Throwable $e) use ($course) {
            $this->handlePipelineFailure($course, $e);
        })
        ->dispatch();
    }

    /**
     * Broadcast a progress event via Laravel Reverb.
     */
    public function broadcastProgress(
        Course $course,
        string $step,
        int    $progress,
        string $status,
        string $message = null
    ): void {
        $stepInfo = self::STEPS[$step] ?? ['label' => $step, 'progress' => $progress];

        broadcast(new PipelineProgressUpdated(
            courseId:  $course->id,
            userId:    $course->user_id,
            step:      $step,
            stepLabel: $stepInfo['label'],
            progress:  $progress,
            status:    $status,
            message:   $message ?? $stepInfo['label'],
        ))->toOthers();
    }

    /**
     * Handle a pipeline failure gracefully.
     * The user receives a human-readable message, never a raw exception.
     */
    private function handlePipelineFailure(Course $course, \Throwable $e): void
    {
        $course->updateStatus('failed', null, 'Une étape de la génération a échoué.');

        Log::error('Pipeline failure', [
            'course_id' => $course->id,
            'error'     => $e->getMessage(),
            'trace'     => $e->getTraceAsString(),
        ]);

        broadcast(new PipelineProgressUpdated(
            courseId:  $course->id,
            userId:    $course->user_id,
            step:      'failed',
            stepLabel: 'Erreur de génération',
            progress:  0,
            status:    'failed',
            message:   'Une étape a échoué. Vous pouvez relancer la génération depuis votre tableau de bord.',
        ));
    }
}
