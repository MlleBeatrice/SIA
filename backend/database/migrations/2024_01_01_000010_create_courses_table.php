<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('courses', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');

            $table->string('title');
            $table->text('description')->nullable();

            // Source
            $table->enum('source_type', ['pdf', 'text'])->default('text');
            $table->string('original_filename')->nullable();
            $table->string('file_path')->nullable()
                  ->comment('R2 storage path for the original PDF');
            $table->longText('raw_text')->nullable()
                  ->comment('Extracted text content');

            // User preferences at time of creation (snapshot for reproducibility)
            $table->enum('level', ['middle_school', 'high_school', 'university', 'professional'])
                  ->default('high_school');
            $table->string('field_of_study')->nullable();
            $table->enum('preferred_comic_style', ['cartoon', 'realistic', 'manga', 'minimalist'])
                  ->default('cartoon');

            // Pipeline status
            $table->enum('status', [
                'pending',
                'extracting',
                'summarizing',
                'writing_story',
                'awaiting_validation',
                'generating_scenes',
                'generating_images',
                'assembling_comic',
                'generating_quiz',
                'completed',
                'failed',
            ])->default('pending');

            $table->text('error_message')->nullable();
            $table->unsignedTinyInteger('pipeline_progress')->default(0)
                  ->comment('0-100 percent completion');

            $table->timestamps();
            $table->softDeletes();

            $table->index(['user_id', 'status']);
            $table->index(['user_id', 'created_at']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('courses');
    }
};
