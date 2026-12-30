<?php

namespace App\Jobs;

use App\Events\PipelineProgressUpdated;
use App\Models\ComicScene;
use App\Models\Course;
use App\Models\ProcessingJob;
use App\Services\AI\AiProviderService;
use App\Services\AI\ImoleService;
use App\Services\AI\PromptBuilderService;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;

class GenerateScenesJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries   = 3;
    public int $timeout = 300;

    public function __construct(public Course $course) {}

    public function handle(AiProviderService $ai, PromptBuilderService $promptBuilder): void
    {
        $job = ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'generating_scenes')->first();
        $job?->markAsProcessing();

        $this->broadcast('processing', 50, 'Découpage de l\'histoire en scènes...');

        $user  = $this->course->user;
        $story = $this->course->story;

        if (! $story) {
            throw new \RuntimeException('Aucune histoire disponible pour le découpage en scènes.');
        }

        $storyContent = $story->getFinalContent();
        $prompt = $promptBuilder->buildSceneBreakdownPrompt($storyContent, $user);
        $scenes = $ai->generateJson($prompt);

        // Clear previous scenes
        ComicScene::where('course_id', $this->course->id)->delete();

        foreach ($scenes as $sceneData) {
            $imagePrompt = $promptBuilder->buildImagePrompt($sceneData, $user);

            ComicScene::create([
                'course_id'         => $this->course->id,
                'scene_order'       => $sceneData['scene_order'],
                'setting'           => $sceneData['setting'] ?? null,
                'characters'        => $sceneData['characters'] ?? [],
                'dialogue'          => $sceneData['dialogue'] ?? null,
                'emotion'           => $sceneData['emotion'] ?? null,
                'visual_description'=> $sceneData['visual_description'] ?? '',
                'image_prompt'      => $imagePrompt,
                'image_status'      => 'pending',
                'comic_style'       => $this->course->preferred_comic_style,
            ]);
        }

        $this->course->updateStatus('generating_images', 55);
        $job?->markAsDone(count($scenes) . ' scènes créées.');
        $this->broadcast('done', 55, count($scenes) . ' scènes prêtes pour les illustrations.');
    }

    public function failed(\Throwable $exception): void
    {
        $message = 'Le découpage en scènes a échoué. Veuillez réessayer.';
        ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'generating_scenes')->first()?->markAsFailed($message);
        $this->course->updateStatus('failed', null, $message);
        $this->broadcast('failed', 0, $message);
    }

    private function broadcast(string $status, int $progress, string $message): void
    {
        broadcast(new PipelineProgressUpdated(
            courseId:  $this->course->id,
            userId:    $this->course->user_id,
            step:      'generating_scenes',
            stepLabel: 'Découpage en scènes',
            progress:  $progress,
            status:    $status,
            message:   $message,
        ));
    }
}
