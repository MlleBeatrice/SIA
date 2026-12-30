<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Story extends Model
{
    protected $fillable = [
        'course_id',
        'content',
        'validated_content',
        'is_validated',
        'validated_at',
        'edit_history',
        'model_used',
        'token_count',
    ];

    protected function casts(): array
    {
        return [
            'is_validated' => 'boolean',
            'validated_at' => 'datetime',
            'edit_history' => 'array',
        ];
    }

    public function course(): BelongsTo
    {
        return $this->belongsTo(Course::class);
    }

    public function validate(string $content): void
    {
        // Save previous version in history
        $history   = $this->edit_history ?? [];
        $history[] = [
            'content'    => $this->validated_content ?? $this->content,
            'saved_at'   => now()->toIso8601String(),
        ];

        $this->update([
            'validated_content' => $content,
            'is_validated'      => true,
            'validated_at'      => now(),
            'edit_history'      => $history,
        ]);
    }

    public function getFinalContent(): string
    {
        return $this->validated_content ?? $this->content;
    }
}
