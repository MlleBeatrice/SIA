<?php

use App\Http\Controllers\AuthController;
use App\Http\Controllers\ComicController;
use App\Http\Controllers\CourseController;
use App\Http\Controllers\QuizController;
use App\Http\Controllers\UserController;
use Illuminate\Support\Facades\Route;

/*
|--------------------------------------------------------------------------
| SIA API Routes
|--------------------------------------------------------------------------
*/

// ── Public ──────────────────────────────────────────────────────────────────

Route::post('/register', [AuthController::class, 'register'])
     ->middleware('throttle:10,1');

Route::post('/login', [AuthController::class, 'login'])
     ->middleware('throttle:10,1');

// ── Authenticated ────────────────────────────────────────────────────────────

Route::middleware(['auth:sanctum', 'App\Http\Middleware\TrackUserActivity'])
     ->group(function () {

    // Auth
    Route::post('/logout', [AuthController::class, 'logout']);
    Route::get('/user',    [AuthController::class, 'me']);

    // Profile & settings
    Route::get('/user/profile',  [UserController::class, 'profile']);
    Route::put('/user/profile',  [UserController::class, 'updateProfile']);
    Route::get('/user/stats',    [UserController::class, 'stats']);

    // Onboarding
    Route::post('/onboarding/step', [UserController::class, 'onboardingStep'])
         ->middleware('throttle:20,1');

    // ── Courses (onboarding must be done before creating) ──────────────────

    Route::get('/courses',  [CourseController::class, 'index']);
    Route::get('/courses/{id}',        [CourseController::class, 'show']);
    Route::get('/courses/{id}/status', [CourseController::class, 'status']);
    Route::delete('/courses/{id}',     [CourseController::class, 'destroy']);

    Route::post('/courses/{id}/validate-story', [CourseController::class, 'validateStory']);
    Route::post('/courses/{id}/feedback',       [UserController::class,   'submitFeedback'])
         ->middleware('throttle:10,60');

    // Course creation requires completed onboarding
    Route::post('/courses', [CourseController::class, 'store'])
         ->middleware([
             'App\Http\Middleware\EnsureOnboardingComplete',
             'throttle:20,1440', // 20 imports per day per user
         ]);

    // Comic
    Route::get('/courses/{courseId}/comic', [ComicController::class, 'show']);

    // Quiz
    Route::get('/courses/{courseId}/quiz',  [QuizController::class, 'show']);
    Route::post('/quizzes/{quizId}/submit', [QuizController::class, 'submit'])
         ->middleware('throttle:30,60');
});
