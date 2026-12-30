<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('user_activities', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');
            $table->foreignId('course_id')->nullable()
                  ->constrained()->onDelete('set null');

            $table->enum('activity_type', [
                'course_imported',
                'story_generated',
                'comic_generated',
                'quiz_started',
                'quiz_completed',
                'onboarding_step',
                'profile_updated',
            ]);

            $table->json('metadata')->nullable()
                  ->comment('Additional context (score, duration, step number…)');

            $table->timestamp('created_at')->useCurrent();

            // Compound index for fast user dashboard queries
            $table->index(['user_id', 'created_at'], 'idx_user_activity');
            $table->index(['user_id', 'activity_type']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('user_activities');
    }
};
