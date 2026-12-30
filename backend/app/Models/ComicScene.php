<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class ComicScene extends Model
{
    protected $fillable = [
        'course_id',
        'scene_order',
        'setting',
        'characters',
        'dialogue',
        'emotion',
        'visual_description',
        'image_prompt',
        'image_url',
        'image_status',
        'comic_style',
    ];

    protected function casts(): array
    {
        return [
            'characters' => 'array',
        ];
    }

    public function course(): BelongsTo
    {
        return $this->belongsTo(Course::class);
    }
}
