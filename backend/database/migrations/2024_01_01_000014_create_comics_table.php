<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('comics', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')->constrained()->onDelete('cascade');

            $table->string('pdf_url')->nullable()
                  ->comment('R2 URL of the assembled comic PDF');
            $table->string('cover_url')->nullable()
                  ->comment('R2 URL of the cover image');

            $table->unsignedTinyInteger('total_pages')->default(0);
            $table->unsignedTinyInteger('total_scenes')->default(0);

            $table->enum('status', ['assembling', 'completed', 'failed'])->default('assembling');

            $table->timestamps();

            $table->unique('course_id');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('comics');
    }
};
