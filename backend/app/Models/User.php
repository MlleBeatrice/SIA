<?php

namespace App\Models;

use Illuminate\Contracts\Auth\MustVerifyEmail;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\Relations\HasOne;
use Illuminate\Database\Eloquent\SoftDeletes;
use Illuminate\Foundation\Auth\User as Authenticatable;
use Illuminate\Notifications\Notifiable;
use Laravel\Sanctum\HasApiTokens;

class User extends Authenticatable implements MustVerifyEmail
{
    use HasApiTokens, HasFactory, Notifiable, SoftDeletes;

    protected $fillable = [
        'name',
        'email',
        'password',
        'role',
        'level',
        'field_of_study',
        'learning_goals',
        'preferred_comic_style',
        'onboarding_completed',
        'created_via',
        'provider_id',
        'last_active_at',
    ];

    protected $hidden = [
        'password',
        'remember_token',
        'provider_id',
    ];

    protected function casts(): array
    {
        return [
            'email_verified_at'    => 'datetime',
            'last_active_at'       => 'datetime',
            'password'             => 'hashed',
            'learning_goals'       => 'array',
            'onboarding_completed' => 'boolean',
        ];
    }

    // -------------------------------------------------------------------------
    // Relationships
    // -------------------------------------------------------------------------

    public function settings(): HasOne
    {
        return $this->hasOne(UserSettings::class);
    }

    public function courses(): HasMany
    {
        return $this->hasMany(Course::class);
    }

    public function activities(): HasMany
    {
        return $this->hasMany(UserActivity::class);
    }

    public function feedback(): HasMany
    {
        return $this->hasMany(UserFeedback::class);
    }

    public function quizAttempts(): HasMany
    {
        return $this->hasMany(QuizAttempt::class);
    }

    // -------------------------------------------------------------------------
    // Helpers
    // -------------------------------------------------------------------------

    public function getVocabularyLevel(): string
    {
        return match($this->level) {
            'middle_school' => 'simple',
            'high_school'   => 'accessible',
            'university'    => 'précis',
            'professional'  => 'expert',
            default         => 'accessible',
        };
    }

    public function getStoryLength(): int
    {
        return config("ai.prompts.story_length.{$this->level}", 500);
    }

    public function getQuizQuestionsCount(): int
    {
        return config("ai.prompts.quiz_questions.{$this->level}", 10);
    }

    public function touchActivity(): void
    {
        $this->forceFill(['last_active_at' => now()])->saveQuietly();
    }
}
