<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('quizzes', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')->constrained()->onDelete('cascade');

            $table->string('title');
            $table->unsignedTinyInteger('total_questions')->default(0);
            $table->enum('difficulty', ['middle_school', 'high_school', 'university', 'professional'])
                  ->default('high_school');

            $table->string('model_used')->nullable();
            $table->timestamps();

            $table->unique('course_id');
        });

        Schema::create('quiz_questions', function (Blueprint $table) {
            $table->id();
            $table->foreignId('quiz_id')->constrained()->onDelete('cascade');

            $table->unsignedTinyInteger('question_order');
            $table->text('question');
            $table->json('choices')
                  ->comment('Array of {label: string, text: string} objects');
            $table->string('correct_answer')
                  ->comment('Label of the correct choice (A, B, C, D)');
            $table->text('explanation')->nullable()
                  ->comment('Explanation of the correct answer');
            $table->enum('type', ['multiple_choice', 'true_false', 'application'])
                  ->default('multiple_choice');

            $table->timestamps();

            $table->index(['quiz_id', 'question_order']);
        });

        Schema::create('quiz_attempts', function (Blueprint $table) {
            $table->id();
            $table->foreignId('quiz_id')->constrained()->onDelete('cascade');
            $table->foreignId('user_id')->constrained()->onDelete('cascade');

            $table->json('answers')
                  ->comment('Array of {question_id, chosen_answer} objects');
            $table->unsignedTinyInteger('score')->default(0)
                  ->comment('Number of correct answers');
            $table->unsignedTinyInteger('total')->default(0);
            $table->unsignedSmallInteger('duration_seconds')->nullable()
                  ->comment('Time spent on the quiz');

            $table->timestamp('completed_at')->nullable();
            $table->timestamps();

            $table->index(['user_id', 'quiz_id']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('quiz_attempts');
        Schema::dropIfExists('quiz_questions');
        Schema::dropIfExists('quizzes');
    }
};
