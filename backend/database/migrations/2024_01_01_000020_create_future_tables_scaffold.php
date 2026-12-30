<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

/*
|--------------------------------------------------------------------------
| Future Features Scaffold (V2+)
|--------------------------------------------------------------------------
|
| These tables are created now with minimal structure to preserve
| referential integrity and future extensibility.
| They are NOT actively used in V1 but are ready for development.
|
*/

return new class extends Migration
{
    public function up(): void
    {
        // Flashcards (V2)
        Schema::create('flashcards', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')->constrained()->onDelete('cascade');
            $table->foreignId('user_id')->constrained()->onDelete('cascade');

            $table->text('front')->comment('Question / concept');
            $table->text('back')->comment('Answer / definition');
            $table->unsignedTinyInteger('card_order')->default(0);

            // Spaced repetition data (V3)
            $table->timestamp('next_review_at')->nullable();
            $table->unsignedTinyInteger('ease_factor')->default(250);
            $table->unsignedSmallInteger('interval_days')->default(1);

            $table->timestamps();
            $table->index(['user_id', 'next_review_at']);
        });

        // Exams (V2)
        Schema::create('exams', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')->constrained()->onDelete('cascade');
            $table->foreignId('user_id')->constrained()->onDelete('cascade');

            $table->string('title');
            $table->unsignedTinyInteger('duration_minutes')->default(60);
            $table->json('question_ids')->nullable();
            $table->enum('status', ['draft', 'active', 'archived'])->default('draft');

            $table->timestamps();
        });

        // Subscriptions (V2)
        Schema::create('subscriptions', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');

            $table->string('plan')->default('free')
                  ->comment('free|starter|pro|school');
            $table->string('stripe_customer_id')->nullable();
            $table->string('stripe_subscription_id')->nullable();
            $table->enum('status', ['active', 'past_due', 'canceled', 'trialing'])
                  ->default('active');
            $table->timestamp('trial_ends_at')->nullable();
            $table->timestamp('current_period_ends_at')->nullable();

            $table->timestamps();
            $table->unique('user_id');
        });

        // Progress tracking (V2)
        Schema::create('progress_tracking', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');
            $table->foreignId('course_id')->constrained()->onDelete('cascade');

            $table->unsignedTinyInteger('comic_progress')->default(0)
                  ->comment('Percentage of comic pages read (0-100)');
            $table->boolean('quiz_passed')->default(false);
            $table->unsignedTinyInteger('best_quiz_score')->nullable();
            $table->unsignedSmallInteger('time_spent_minutes')->default(0);

            $table->timestamp('last_accessed_at')->nullable();
            $table->timestamps();

            $table->unique(['user_id', 'course_id']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('progress_tracking');
        Schema::dropIfExists('subscriptions');
        Schema::dropIfExists('exams');
        Schema::dropIfExists('flashcards');
    }
};
