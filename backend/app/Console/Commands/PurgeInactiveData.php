<?php

namespace App\Console\Commands;

use App\Models\Course;
use App\Models\User;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;

/**
 * PurgeInactiveData
 *
 * RGPD — purge les cours et fichiers associés des utilisateurs inactifs.
 * Planifier dans app/Console/Kernel.php : ->monthly()
 */
class PurgeInactiveData extends Command
{
    protected $signature   = 'sia:purge-inactive {--dry-run : Simuler sans supprimer}';
    protected $description = 'Purge les données des comptes inactifs depuis plus de 90 jours (RGPD)';

    public function handle(): int
    {
        $retentionDays = (int) env('DATA_RETENTION_INACTIVE_COURSES', 90);
        $cutoff        = now()->subDays($retentionDays);
        $isDryRun      = $this->option('dry-run');

        $this->info("Purge des cours inactifs depuis plus de {$retentionDays} jours...");
        if ($isDryRun) {
            $this->warn('Mode dry-run : aucune suppression réelle.');
        }

        $courses = Course::where('updated_at', '<', $cutoff)
            ->whereHas('user', fn ($q) => $q->where('last_active_at', '<', $cutoff))
            ->withTrashed()
            ->get();

        $count = 0;
        foreach ($courses as $course) {
            $this->line("  Course #{$course->id}: {$course->title}");

            if (! $isDryRun) {
                // Delete R2 files
                if ($course->file_path) {
                    Storage::disk('r2')->delete($course->file_path);
                }

                // Delete comic files
                $pdfPath   = "comics/{$course->id}/comic.pdf";
                $coverPath = "comics/{$course->id}/cover.png";
                Storage::disk('r2')->delete([$pdfPath, $coverPath]);

                // Delete scene images
                foreach ($course->scenes as $scene) {
                    if ($scene->image_url) {
                        Storage::disk('r2')->delete("comics/{$course->id}/scenes/scene_{$scene->scene_order}.png");
                    }
                }

                $course->forceDelete();
                $count++;
            }
        }

        Log::info("PurgeInactiveData: {$count} courses purged.", [
            'dry_run'  => $isDryRun,
            'cut_off'  => $cutoff->toIso8601String(),
        ]);

        $this->info($isDryRun
            ? "{$courses->count()} cours seraient supprimés."
            : "{$count} cours supprimés.");

        return Command::SUCCESS;
    }
}
