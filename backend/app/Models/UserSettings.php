<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class UserSettings extends Model
{
    protected $table = 'user_settings';

    protected $fillable = [
        'user_id',
        'theme',
        'language',
        'notifications_email',
        'notifications_browser',
        'font_size',
        'quiz_timer',
        'auto_play_comic',
    ];

    protected function casts(): array
    {
        return [
            'notifications_email'   => 'boolean',
            'notifications_browser' => 'boolean',
            'quiz_timer'            => 'boolean',
            'auto_play_comic'       => 'boolean',
        ];
    }

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
