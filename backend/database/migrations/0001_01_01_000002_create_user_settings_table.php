<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('user_settings', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');

            $table->enum('theme', ['light', 'dark'])->default('light');
            $table->enum('language', ['fr', 'en'])->default('fr');
            $table->boolean('notifications_email')->default(true);
            $table->boolean('notifications_browser')->default(true);
            $table->enum('font_size', ['normal', 'large', 'xlarge'])->default('normal');
            $table->boolean('quiz_timer')->default(false);
            $table->boolean('auto_play_comic')->default(true);

            $table->timestamps();

            $table->unique('user_id');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('user_settings');
    }
};
