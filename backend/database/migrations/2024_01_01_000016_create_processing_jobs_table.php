<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('processing_jobs', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')->constrained()->onDelete('cascade');
            $table->foreignId('user_id')->constrained()->onDelete('cascade');

            $table->string('step')
                  ->comment('extraction|summarizing|writing_story|generating_scenes|generating_images|assembling_comic|generating_quiz');
            $table->enum('status', ['pending', 'processing', 'done', 'failed'])
                  ->default('pending');

            $table->unsignedTinyInteger('attempt')->default(1)
                  ->comment('Current attempt number (max 3)');
            $table->unsignedTinyInteger('max_attempts')->default(3);

            $table->text('message')->nullable()
                  ->comment('Human-readable status message (never raw technical error)');
            $table->json('metadata')->nullable()
                  ->comment('Additional step-specific data');

            $table->timestamp('started_at')->nullable();
            $table->timestamp('completed_at')->nullable();
            $table->timestamp('failed_at')->nullable();

            $table->timestamps();

            $table->index(['course_id', 'step', 'status']);
            $table->index(['user_id', 'created_at']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('processing_jobs');
    }
};
