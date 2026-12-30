<?php

namespace App\Http\Controllers;

use App\Models\Course;
use App\Models\Quiz;
use App\Models\QuizAttempt;
use App\Models\UserActivity;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class QuizController extends Controller
{
    /**
     * GET /api/courses/{courseId}/quiz
     */
    public function show(Request $request, int $courseId): JsonResponse
    {
        $course = $request->user()->courses()->findOrFail($courseId);
        $quiz   = $course->quiz()->with('questions')->firstOrFail();

        // Track quiz start
        UserActivity::firstOrCreate(
            [
                'user_id'       => $request->user()->id,
                'course_id'     => $courseId,
                'activity_type' => 'quiz_started',
            ],
            ['metadata' => ['quiz_id' => $quiz->id]]
        );

        return response()->json(['quiz' => $quiz]);
    }

    /**
     * POST /api/quizzes/{quizId}/submit
     */
    public function submit(Request $request, int $quizId): JsonResponse
    {
        $data = $request->validate([
            'answers'          => ['required', 'array'],
            'answers.*.question_id' => ['required', 'integer'],
            'answers.*.chosen'      => ['required', 'string', 'in:A,B,C,D'],
            'duration_seconds' => ['sometimes', 'integer', 'min:0'],
        ]);

        $quiz = Quiz::with('questions')->findOrFail($quizId);

        // Verify the quiz belongs to a course owned by this user
        $quiz->course->where('user_id', $request->user()->id)->firstOrFail();

        // Score the attempt
        $correct = 0;
        foreach ($data['answers'] as $answer) {
            $question = $quiz->questions->find($answer['question_id']);
            if ($question && $question->correct_answer === $answer['chosen']) {
                $correct++;
            }
        }

        $attempt = QuizAttempt::create([
            'quiz_id'          => $quizId,
            'user_id'          => $request->user()->id,
            'answers'          => $data['answers'],
            'score'            => $correct,
            'total'            => $quiz->questions->count(),
            'duration_seconds' => $data['duration_seconds'] ?? null,
            'completed_at'     => now(),
        ]);

        // Track activity
        UserActivity::create([
            'user_id'       => $request->user()->id,
            'course_id'     => $quiz->course_id,
            'activity_type' => 'quiz_completed',
            'metadata'      => [
                'score'      => $correct,
                'total'      => $quiz->questions->count(),
                'percentage' => $attempt->getScorePercentage(),
            ],
        ]);

        return response()->json([
            'attempt'    => $attempt,
            'score'      => $correct,
            'total'      => $quiz->questions->count(),
            'percentage' => $attempt->getScorePercentage(),
            'questions'  => $quiz->questions->map(fn ($q) => [
                'id'             => $q->id,
                'question'       => $q->question,
                'choices'        => $q->choices,
                'correct_answer' => $q->correct_answer,
                'explanation'    => $q->explanation,
                'user_answer'    => collect($data['answers'])
                    ->firstWhere('question_id', $q->id)['chosen'] ?? null,
            ]),
        ]);
    }
}
