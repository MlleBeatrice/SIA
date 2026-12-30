<?php

namespace App\Http\Controllers;

use App\Models\Course;
use App\Models\UserActivity;
use App\Services\Processing\PipelineService;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Str;

class CourseController extends Controller
{
    public function __construct(private PipelineService $pipeline) {}

    /**
     * GET /api/courses
     */
    public function index(Request $request): JsonResponse
    {
        $courses = $request->user()
            ->courses()
            ->withCount('scenes')
            ->with(['comic:id,course_id,cover_url,status', 'quiz:id,course_id,total_questions'])
            ->orderBy('created_at', 'desc')
            ->paginate(12);

        return response()->json($courses);
    }

    /**
     * POST /api/courses
     * Accepts either a PDF file or raw text.
     */
    public function store(Request $request): JsonResponse
    {
        $request->validate([
            'title'      => ['required', 'string', 'max:255'],
            'source_type'=> ['required', 'in:pdf,text'],
            'file'       => ['required_if:source_type,pdf', 'file', 'mimes:pdf', 'max:10240'],
            'text'       => ['required_if:source_type,text', 'string', 'min:100'],
        ]);

        $user = $request->user();
        $data = [
            'user_id'               => $user->id,
            'title'                 => $request->title,
            'source_type'           => $request->source_type,
            'level'                 => $user->level,
            'field_of_study'        => $user->field_of_study,
            'preferred_comic_style' => $user->preferred_comic_style,
            'status'                => 'pending',
        ];

        if ($request->source_type === 'pdf') {
            $file     = $request->file('file');
            $filename = Str::uuid() . '.pdf';
            $path     = "pdfs/{$user->id}/{$filename}";

            Storage::disk('r2')->putFileAs("pdfs/{$user->id}", $file, $filename, [
                'ContentType' => 'application/pdf',
            ]);

            $data['file_path']         = $path;
            $data['original_filename'] = $file->getClientOriginalName();
        } else {
            $data['raw_text'] = $request->text;
        }

        $course = Course::create($data);

        // Track activity
        UserActivity::create([
            'user_id'       => $user->id,
            'course_id'     => $course->id,
            'activity_type' => 'course_imported',
        ]);

        // Start the pipeline
        $this->pipeline->start($course);

        return response()->json(['course' => $course], 201);
    }

    /**
     * GET /api/courses/{id}
     */
    public function show(Request $request, int $id): JsonResponse
    {
        $course = $request->user()->courses()
            ->with(['summary', 'story', 'scenes', 'comic', 'quiz.questions', 'processingJobs'])
            ->findOrFail($id);

        return response()->json(['course' => $course]);
    }

    /**
     * GET /api/courses/{id}/status
     */
    public function status(Request $request, int $id): JsonResponse
    {
        $course = $request->user()->courses()
            ->with('processingJobs')
            ->findOrFail($id);

        return response()->json([
            'course_id'         => $course->id,
            'status'            => $course->status,
            'pipeline_progress' => $course->pipeline_progress,
            'error_message'     => $course->error_message,
            'steps'             => $course->processingJobs,
        ]);
    }

    /**
     * POST /api/courses/{id}/validate-story
     * User validates (or edits) the generated story.
     */
    public function validateStory(Request $request, int $id): JsonResponse
    {
        $course = $request->user()->courses()->findOrFail($id);

        if (! $course->isAwaitingValidation()) {
            return response()->json(['message' => 'Cette action n\'est pas disponible à cette étape.'], 422);
        }

        $data = $request->validate([
            'content' => ['required', 'string', 'min:50'],
        ]);

        $course->story->validate($data['content']);

        // Continue pipeline
        $this->pipeline->continueAfterValidation($course);

        return response()->json(['message' => 'Histoire validée. La création de la bande dessinée commence.']);
    }

    /**
     * DELETE /api/courses/{id}
     */
    public function destroy(Request $request, int $id): JsonResponse
    {
        $course = $request->user()->courses()->findOrFail($id);

        // Clean up R2 files
        if ($course->file_path) {
            Storage::disk('r2')->delete($course->file_path);
        }

        $course->delete();

        return response()->json(['message' => 'Cours supprimé.']);
    }
}
