<?php

namespace App\Http\Controllers;

use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class ComicController extends Controller
{
    /**
     * GET /api/courses/{courseId}/comic
     */
    public function show(Request $request, int $courseId): JsonResponse
    {
        $course = $request->user()->courses()
            ->with(['comic', 'scenes' => fn ($q) => $q->where('image_status', 'done')])
            ->findOrFail($courseId);

        if (! $course->comic || $course->comic->status !== 'completed') {
            return response()->json([
                'message' => 'La bande dessinée n\'est pas encore disponible.',
                'status'  => $course->comic?->status ?? 'not_started',
            ], 404);
        }

        return response()->json([
            'comic'  => $course->comic,
            'scenes' => $course->scenes,
        ]);
    }
}
