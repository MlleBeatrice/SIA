<?php

namespace App\Jobs;

use App\Events\PipelineProgressUpdated;
use App\Models\ComicScene;
use App\Models\Course;
use App\Models\ProcessingJob;
use App\Services\AI\RemakeFaceService;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;
use Illuminate\Support\Facades\Log;

class GenerateImagesJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries   = 3;
    public int $timeout = 600; // Image generation is slow

    public function __construct(public Course $course) {}

    public function handle(RemakeFaceService $imageGenerator): void
    {
        $job = ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'generating_images')->first();
        $job?->markAsProcessing();

        $scenes = ComicScene::where('course_id', $this->course->id)
            ->orderBy('scene_order')
            ->get();

        $total     = $scenes->count();
        $completed = 0;

        foreach ($scenes as $scene) {
            $this->broadcast(
                'processing',
                55 + (int)(($completed / $total) * 20),
                "Illustration de la scène {$scene->scene_order}/{$total}..."
            );

            try {
                $scene->update(['image_status' => 'generating']);

                $imageUrl = $imageGenerator->generatePanel(
                    prompt:     $scene->image_prompt,
                    style:      $scene->comic_style,
                    sceneOrder: $scene->scene_order,
                    courseId:   $this->course->id
                );

                $scene->update([
                    'image_url'    => $imageUrl,
                    'image_status' => 'done',
                ]);

                $completed++;

            } catch (\Throwable $e) {
                Log::error("Image generation failed for scene {$scene->scene_order}", [
                    'course_id' => $this->course->id,
                    'error'     => $e->getMessage(),
                ]);

                $scene->update(['image_status' => 'failed']);
                // Continue with other scenes, do not fail the whole job
            }
        }

        if ($completed === 0) {
            throw new \RuntimeException('Toutes les illustrations ont échoué.');
        }

        $this->course->updateStatus('assembling_comic', 75);
        $job?->markAsDone("{$completed}/{$total} illustrations créées.");
        $this->broadcast('done', 75, "{$completed} illustrations créées. Assemblage en cours...");
    }

    public function failed(\Throwable $exception): void
    {
        $message = 'La génération des illustrations a échoué. Veuillez réessayer.';
        ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'generating_images')->first()?->markAsFailed($message);
        $this->course->updateStatus('failed', null, $message);
        $this->broadcast('failed', 0, $message);
    }

    private function broadcast(string $status, int $progress, string $message): void
    {
        broadcast(new PipelineProgressUpdated(
            courseId:  $this->course->id,
            userId:    $this->course->user_id,
            step:      'generating_images',
            stepLabel: 'Création des illustrations',
            progress:  $progress,
            status:    $status,
            message:   $message,
        ));
    }
}
