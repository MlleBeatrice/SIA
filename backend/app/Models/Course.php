<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\Relations\HasOne;
use Illuminate\Database\Eloquent\SoftDeletes;

class Course extends Model
{
    use HasFactory, SoftDeletes;

    protected $fillable = [
        'user_id',
        'title',
        'description',
        'source_type',
        'original_filename',
        'file_path',
        'raw_text',
        'level',
        'field_of_study',
        'preferred_comic_style',
        'status',
        'error_message',
        'pipeline_progress',
    ];

    protected function casts(): array
    {
        return [
            'pipeline_progress' => 'integer',
        ];
    }

    // -------------------------------------------------------------------------
    // Relationships
    // -------------------------------------------------------------------------

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    public function summary(): HasOne
    {
        return $this->hasOne(Summary::class);
    }

    public function story(): HasOne
    {
        return $this->hasOne(Story::class);
    }

    public function scenes(): HasMany
    {
        return $this->hasMany(ComicScene::class)->orderBy('scene_order');
    }

    public function comic(): HasOne
    {
        return $this->hasOne(Comic::class);
    }

    public function quiz(): HasOne
    {
        return $this->hasOne(Quiz::class);
    }

    public function processingJobs(): HasMany
    {
        return $this->hasMany(ProcessingJob::class);
    }

    public function activities(): HasMany
    {
        return $this->hasMany(UserActivity::class);
    }

    public function feedback(): HasMany
    {
        return $this->hasMany(UserFeedback::class);
    }

    // -------------------------------------------------------------------------
    // Status helpers
    // -------------------------------------------------------------------------

    public function isCompleted(): bool
    {
        return $this->status === 'completed';
    }

    public function isFailed(): bool
    {
        return $this->status === 'failed';
    }

    public function isProcessing(): bool
    {
        return ! in_array($this->status, ['pending', 'awaiting_validation', 'completed', 'failed']);
    }

    public function isAwaitingValidation(): bool
    {
        return $this->status === 'awaiting_validation';
    }

    public function updateStatus(string $status, int $progress = null, string $error = null): void
    {
        $data = ['status' => $status];

        if ($progress !== null) {
            $data['pipeline_progress'] = $progress;
        }
        if ($error !== null) {
            $data['error_message'] = $error;
        }

        $this->update($data);
    }
}
