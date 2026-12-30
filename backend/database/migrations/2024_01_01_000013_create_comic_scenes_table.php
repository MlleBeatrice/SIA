<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('comic_scenes', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')->constrained()->onDelete('cascade');

            $table->unsignedTinyInteger('scene_order')
                  ->comment('1-based order within the comic');

            // Scene metadata from IA breakdown
            $table->text('setting')->nullable()
                  ->comment('Physical setting / décor');
            $table->json('characters')->nullable()
                  ->comment('Array of character names/descriptions');
            $table->text('dialogue')->nullable();
            $table->string('emotion')->nullable()
                  ->comment('Dominant emotion in the scene');
            $table->text('visual_description')
                  ->comment('Detailed visual description for image generation');

            // Image generation
            $table->text('image_prompt')->nullable()
                  ->comment('Final prompt sent to Imole API');
            $table->string('image_url')->nullable()
                  ->comment('R2 URL of the generated panel image');
            $table->string('image_status')
                  ->default('pending')
                  ->comment('pending|generating|done|failed');

            $table->enum('comic_style', ['cartoon', 'realistic', 'manga', 'minimalist'])
                  ->default('cartoon');

            $table->timestamps();

            $table->index(['course_id', 'scene_order']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('comic_scenes');
    }
};
