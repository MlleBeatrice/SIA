<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('stories', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')->constrained()->onDelete('cascade');

            $table->longText('content')
                  ->comment('The pedagogical story text');
            $table->longText('validated_content')->nullable()
                  ->comment('Version validated/edited by the user');
            $table->boolean('is_validated')->default(false);
            $table->timestamp('validated_at')->nullable();

            // Version history stored as JSON array of previous versions
            $table->json('edit_history')->nullable();

            $table->string('model_used')->nullable();
            $table->unsignedInteger('token_count')->nullable();

            $table->timestamps();

            $table->unique('course_id');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('stories');
    }
};
