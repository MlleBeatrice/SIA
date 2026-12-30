<?php

namespace App\Jobs;

use App\Events\PipelineProgressUpdated;
use App\Models\Course;
use App\Models\ProcessingJob;
use App\Models\UserActivity;
use App\Services\Processing\ComicAssemblerService;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;

class AssembleComicJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries   = 3;
    public int $timeout = 300;

    public function __construct(public Course $course) {}

    public function handle(ComicAssemblerService $assembler): void
    {
        $job = ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'assembling_comic')->first();
        $job?->markAsProcessing();

        $this->broadcast('processing', 80, 'Assemblage de la bande dessinée...');

        $comic = $assembler->assemble($this->course);

        $this->course->updateStatus('generating_quiz', 90);
        $job?->markAsDone('Bande dessinée assemblée.');

        // Track activity
        UserActivity::create([
            'user_id'       => $this->course->user_id,
            'course_id'     => $this->course->id,
            'activity_type' => 'comic_generated',
            'metadata'      => ['pages' => $comic->total_pages],
        ]);

        $this->broadcast('done', 90, 'Bande dessinée prête. Génération du quiz...');
    }

    public function failed(\Throwable $exception): void
    {
        $message = 'L\'assemblage de la bande dessinée a échoué. Veuillez réessayer.';
        ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'assembling_comic')->first()?->markAsFailed($message);
        $this->course->updateStatus('failed', null, $message);
        $this->broadcast('failed', 0, $message);
    }

    private function broadcast(string $status, int $progress, string $message): void
    {
        broadcast(new PipelineProgressUpdated(
            courseId:  $this->course->id,
            userId:    $this->course->user_id,
            step:      'assembling_comic',
            stepLabel: 'Assemblage de la bande dessinée',
            progress:  $progress,
            status:    $status,
            message:   $message,
        ));
    }
}
