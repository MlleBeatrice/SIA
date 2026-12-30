<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

/**
 * Updates last_active_at on each authenticated API request.
 * Throttled to once per 15 minutes to avoid excessive writes.
 */
class TrackUserActivity
{
    public function handle(Request $request, Closure $next): Response
    {
        $response = $next($request);

        if ($request->user()) {
            $user      = $request->user();
            $cacheKey  = "user_active_{$user->id}";

            if (! cache()->has($cacheKey)) {
                $user->touchActivity();
                cache()->put($cacheKey, true, now()->addMinutes(15));
            }
        }

        return $response;
    }
}
