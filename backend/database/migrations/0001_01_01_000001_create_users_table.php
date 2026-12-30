<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('users', function (Blueprint $table) {
            $table->id();

            // Auth fields
            $table->string('name');
            $table->string('email')->unique();
            $table->timestamp('email_verified_at')->nullable();
            $table->string('password')->nullable(); // nullable for OAuth users
            $table->rememberToken();

            // Role
            $table->enum('role', ['student', 'teacher', 'school'])->default('student');

            // Learning profile (used by PromptBuilderService)
            $table->enum('level', ['middle_school', 'high_school', 'university', 'professional'])
                  ->default('high_school');
            $table->string('field_of_study')->nullable()->comment('e.g. Mathématiques, Histoire');
            $table->json('learning_goals')->nullable()
                  ->comment('e.g. ["exam_prep","personal_interest","teaching_others"]');

            // Visual preference (used by ImoleService)
            $table->enum('preferred_comic_style', ['cartoon', 'realistic', 'manga', 'minimalist'])
                  ->default('cartoon');

            // Onboarding
            $table->boolean('onboarding_completed')->default(false);

            // Auth provider
            $table->enum('created_via', ['email', 'google', 'github'])->default('email');
            $table->string('provider_id')->nullable();

            // Activity tracking
            $table->timestamp('last_active_at')->nullable();

            $table->timestamps();
            $table->softDeletes();

            // Indexes
            $table->index(['level', 'field_of_study']);
            $table->index('onboarding_completed');
            $table->index('last_active_at');
        });

        Schema::create('password_reset_tokens', function (Blueprint $table) {
            $table->string('email')->primary();
            $table->string('token');
            $table->timestamp('created_at')->nullable();
        });

        Schema::create('sessions', function (Blueprint $table) {
            $table->string('id')->primary();
            $table->foreignId('user_id')->nullable()->index();
            $table->string('ip_address', 45)->nullable();
            $table->text('user_agent')->nullable();
            $table->longText('payload');
            $table->integer('last_activity')->index();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('sessions');
        Schema::dropIfExists('password_reset_tokens');
        Schema::dropIfExists('users');
    }
};
