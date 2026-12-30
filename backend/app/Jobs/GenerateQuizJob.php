<?php

namespace App\Jobs;

use App\Events\PipelineProgressUpdated;
use App\Models\Course;
use App\Models\ProcessingJob;
use App\Models\Quiz;
use App\Models\QuizQuestion;
use App\Models\UserActivity;
use App\Services\AI\AiProviderService;
use App\Services\AI\PromptBuilderService;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;

class GenerateQuizJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries   = 3;
    public int $timeout = 240;

    public function __construct(public Course $course) {}

    public function handle(AiProviderService $ai, PromptBuilderService $promptBuilder): void
    {
        $job = ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'generating_quiz')->first();
        $job?->markAsProcessing();

        $this->broadcast('processing', 93, 'Génération du quiz...');

        $user   = $this->course->user;
        $prompt = $promptBuilder->buildQuizPrompt($this->course->raw_text, $user);

        $questions = $ai->generateJson($prompt);

        // Create quiz
        $quiz = Quiz::updateOrCreate(
            ['course_id' => $this->course->id],
            [
                'title'           => 'Quiz — ' . $this->course->title,
                'total_questions' => count($questions),
                'difficulty'      => $user->level,
                'model_used'      => config('services.groq.model'),
            ]
        );

        // Clear old questions
        QuizQuestion::where('quiz_id', $quiz->id)->delete();

        foreach ($questions as $q) {
            QuizQuestion::create([
                'quiz_id'        => $quiz->id,
                'question_order' => $q['question_order'],
                'question'       => $q['question'],
                'choices'        => $q['choices'],
                'correct_answer' => $q['correct_answer'],
                'explanation'    => $q['explanation'] ?? null,
                'type'           => $q['type'] ?? 'multiple_choice',
            ]);
        }

        $this->course->updateStatus('completed', 100);
        $job?->markAsDone('Quiz généré. Pipeline terminé.');

        // Track activity
        UserActivity::create([
            'user_id'       => $this->course->user_id,
            'course_id'     => $this->course->id,
            'activity_type' => 'story_generated',
            'metadata'      => ['questions' => count($questions)],
        ]);

        $this->broadcast('done', 100, 'Tout est prêt. Bonne lecture.');
    }

    public function failed(\Throwable $exception): void
    {
        $message = 'La génération du quiz a échoué. Votre bande dessinée est disponible.';
        ProcessingJob::where('course_id', $this->course->id)
            ->where('step', 'generating_quiz')->first()?->markAsFailed($message);
        // Don't fail the whole course — comic is already done
        $this->course->updateStatus('completed', 90);
        $this->broadcast('failed', 90, $message);
    }

    private function broadcast(string $status, int $progress, string $message): void
    {
        broadcast(new PipelineProgressUpdated(
            courseId:  $this->course->id,
            userId:    $this->course->user_id,
            step:      'generating_quiz',
            stepLabel: 'Génération du quiz',
            progress:  $progress,
            status:    $status,
            message:   $message,
        ));
    }
}
