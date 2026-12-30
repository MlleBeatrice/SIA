<?php

namespace Database\Seeders;

use App\Models\User;
use App\Models\UserSettings;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        // Demo student account (for development/testing only)
        $demo = User::firstOrCreate(
            ['email' => 'demo@sia.app'],
            [
                'name'                  => 'Étudiant Demo',
                'password'              => Hash::make('demo-password-change-me'),
                'role'                  => 'student',
                'level'                 => 'high_school',
                'field_of_study'        => 'Mathématiques',
                'learning_goals'        => ['exam_prep', 'personal_interest'],
                'preferred_comic_style' => 'cartoon',
                'onboarding_completed'  => true,
                'email_verified_at'     => now(),
            ]
        );

        UserSettings::firstOrCreate(['user_id' => $demo->id]);

        // Demo teacher account
        $teacher = User::firstOrCreate(
            ['email' => 'teacher@sia.app'],
            [
                'name'                  => 'Professeur Demo',
                'password'              => Hash::make('teacher-password-change-me'),
                'role'                  => 'teacher',
                'level'                 => 'university',
                'field_of_study'        => 'Physique',
                'learning_goals'        => ['teaching_others'],
                'preferred_comic_style' => 'realistic',
                'onboarding_completed'  => true,
                'email_verified_at'     => now(),
            ]
        );

        UserSettings::firstOrCreate(['user_id' => $teacher->id]);

        $this->command->info('Seeding completed. Demo accounts:');
        $this->command->info('  Student: demo@sia.app');
        $this->command->info('  Teacher: teacher@sia.app');
        $this->command->warn('  Remember to change passwords before production!');
    }
}
