<?php

namespace App\Http\Controllers;

use App\Models\AuditLog;
use App\Models\QuizAttempt;
use App\Models\UserActivity;
use App\Models\UserFeedback;
use App\Models\UserSettings;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class UserController extends Controller
{
    /**
     * GET /api/user/profile
     */
    public function profile(Request $request): JsonResponse
    {
        $user = $request->user()->load('settings');

        return response()->json([
            'user' => [
                'id'                    => $user->id,
                'name'                  => $user->name,
                'email'                 => $user->email,
                'role'                  => $user->role,
                'level'                 => $user->level,
                'field_of_study'        => $user->field_of_study,
                'learning_goals'        => $user->learning_goals ?? [],
                'preferred_comic_style' => $user->preferred_comic_style,
                'onboarding_completed'  => $user->onboarding_completed,
                'settings'              => $user->settings,
                'last_active_at'        => $user->last_active_at,
                'created_at'            => $user->created_at,
            ],
        ]);
    }

    /**
     * PUT /api/user/profile
     */
    public function updateProfile(Request $request): JsonResponse
    {
        $user = $request->user();

        $profileData = $request->validate([
            'name'                  => ['sometimes', 'string', 'max:255'],
            'level'                 => ['sometimes', 'in:middle_school,high_school,university,professional'],
            'field_of_study'        => ['sometimes', 'nullable', 'string', 'max:100'],
            'learning_goals'        => ['sometimes', 'array'],
            'learning_goals.*'      => ['in:exam_prep,personal_interest,teaching_others'],
            'preferred_comic_style' => ['sometimes', 'in:cartoon,realistic,manga,minimalist'],
        ]);

        $settingsData = $request->validate([
            'settings.theme'                  => ['sometimes', 'in:light,dark'],
            'settings.language'               => ['sometimes', 'in:fr,en'],
            'settings.notifications_email'    => ['sometimes', 'boolean'],
            'settings.notifications_browser'  => ['sometimes', 'boolean'],
            'settings.font_size'              => ['sometimes', 'in:normal,large,xlarge'],
            'settings.quiz_timer'             => ['sometimes', 'boolean'],
            'settings.auto_play_comic'        => ['sometimes', 'boolean'],
        ]);

        $user->update($profileData);

        if (! empty($settingsData['settings'])) {
            UserSettings::updateOrCreate(
                ['user_id' => $user->id],
                $settingsData['settings']
            );
        }

        UserActivity::create([
            'user_id'       => $user->id,
            'activity_type' => 'profile_updated',
        ]);

        return response()->json([
            'user' => $user->fresh()->load('settings'),
        ]);
    }

    /**
     * GET /api/user/stats
     */
    public function stats(Request $request): JsonResponse
    {
        $user = $request->user();

        $coursesCompleted = UserActivity::where('user_id', $user->id)
            ->where('activity_type', 'comic_generated')
            ->count();

        $quizAttempts = QuizAttempt::where('user_id', $user->id)
            ->whereNotNull('completed_at')
            ->get();

        $avgScore = $quizAttempts->isNotEmpty()
            ? round($quizAttempts->avg(fn ($a) => $a->getScorePercentage()), 1)
            : null;

        $recentActivity = UserActivity::where('user_id', $user->id)
            ->orderBy('created_at', 'desc')
            ->limit(10)
            ->get();

        return response()->json([
            'stats' => [
                'courses_imported'  => UserActivity::where('user_id', $user->id)
                    ->where('activity_type', 'course_imported')->count(),
                'comics_generated'  => $coursesCompleted,
                'quizzes_completed' => $quizAttempts->count(),
                'average_score'     => $avgScore,
            ],
            'recent_activity' => $recentActivity,
        ]);
    }

    /**
     * POST /api/onboarding/step
     */
    public function onboardingStep(Request $request): JsonResponse
    {
        $data = $request->validate([
            'step'                  => ['required', 'integer', 'min:1', 'max:4'],
            'level'                 => ['sometimes', 'in:middle_school,high_school,university,professional'],
            'field_of_study'        => ['sometimes', 'nullable', 'string', 'max:100'],
            'learning_goals'        => ['sometimes', 'array'],
            'learning_goals.*'      => ['in:exam_prep,personal_interest,teaching_others'],
            'preferred_comic_style' => ['sometimes', 'in:cartoon,realistic,manga,minimalist'],
        ]);

        $user = $request->user();
        $step = $data['step'];

        $updates = match ($step) {
            2 => array_filter([
                'level'          => $data['level'] ?? null,
                'field_of_study' => $data['field_of_study'] ?? null,
                'learning_goals' => $data['learning_goals'] ?? null,
            ]),
            3 => ['preferred_comic_style' => $data['preferred_comic_style'] ?? 'cartoon'],
            4 => ['onboarding_completed' => true],
            default => [],
        };

        if (! empty($updates)) {
            $user->update($updates);
        }

        UserActivity::create([
            'user_id'       => $user->id,
            'activity_type' => 'onboarding_step',
            'metadata'      => ['step' => $step],
        ]);

        return response()->json([
            'step'     => $step,
            'complete' => $step === 4,
            'user'     => $user->fresh(),
        ]);
    }

    /**
     * POST /api/courses/{id}/feedback
     */
    public function submitFeedback(Request $request, int $courseId): JsonResponse
    {
        $data = $request->validate([
            'rating'  => ['required', 'integer', 'min:1', 'max:5'],
            'comment' => ['sometimes', 'nullable', 'string', 'max:1000'],
        ]);

        $user = $request->user();

        $feedback = UserFeedback::updateOrCreate(
            ['user_id' => $user->id, 'course_id' => $courseId],
            [
                'rating'  => $data['rating'],
                'comment' => $data['comment'] ?? null,
            ]
        );

        return response()->json(['feedback' => $feedback], 201);
    }
}
