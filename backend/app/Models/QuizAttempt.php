<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class QuizAttempt extends Model
{
    protected $fillable = [
        'quiz_id',
        'user_id',
        'answers',
        'score',
        'total',
        'duration_seconds',
        'completed_at',
    ];

    protected function casts(): array
    {
        return [
            'answers'      => 'array',
            'completed_at' => 'datetime',
        ];
    }

    public function quiz(): BelongsTo
    {
        return $this->belongsTo(Quiz::class);
    }

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    public function getScorePercentage(): float
    {
        if ($this->total === 0) {
            return 0;
        }

        return round(($this->score / $this->total) * 100, 1);
    }
}
