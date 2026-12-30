<?php

use App\Models\Course;
use Illuminate\Support\Facades\Broadcast;

/*
|--------------------------------------------------------------------------
| Broadcast Channel Authorization
|--------------------------------------------------------------------------
*/

Broadcast::channel('pipeline.{courseId}', function ($user, $courseId) {
    // Only allow the course owner to subscribe
    return Course::where('id', $courseId)
        ->where('user_id', $user->id)
        ->exists();
});
