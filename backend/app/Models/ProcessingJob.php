<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class ProcessingJob extends Model
{
    protected $fillable = [
        'course_id',
        'user_id',
        'step',
        'status',
        'attempt',
        'max_attempts',
        'message',
        'metadata',
        'started_at',
        'completed_at',
        'failed_at',
    ];

    protected function casts(): array
    {
        return [
            'metadata'     => 'array',
            'started_at'   => 'datetime',
            'completed_at' => 'datetime',
            'failed_at'    => 'datetime',
        ];
    }

    public function course(): BelongsTo
    {
        return $this->belongsTo(Course::class);
    }

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    public function markAsProcessing(): void
    {
        $this->update([
            'status'     => 'processing',
            'started_at' => now(),
        ]);
    }

    public function markAsDone(string $message = null): void
    {
        $this->update([
            'status'       => 'done',
            'message'      => $message,
            'completed_at' => now(),
        ]);
    }

    public function markAsFailed(string $message): void
    {
        $this->update([
            'status'    => 'failed',
            'message'   => $message,
            'failed_at' => now(),
        ]);
    }

    public function canRetry(): bool
    {
        return $this->attempt < $this->max_attempts;
    }
}
