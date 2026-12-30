<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

/**
 * Blocks pipeline routes if the user has not completed onboarding.
 * Applied selectively to course creation / processing routes.
 */
class EnsureOnboardingComplete
{
    public function handle(Request $request, Closure $next): Response
    {
        $user = $request->user();

        if ($user && ! $user->onboarding_completed) {
            return response()->json([
                'message' => 'Veuillez compléter votre profil avant d\'importer un cours.',
                'redirect' => '/onboarding',
            ], 403);
        }

        return $next($request);
    }
}
