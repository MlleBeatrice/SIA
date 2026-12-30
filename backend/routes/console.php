<?php

use Illuminate\Foundation\Inspiring;
use Illuminate\Support\Facades\Artisan;
use Illuminate\Support\Facades\Schedule;

Artisan::command('inspire', function () {
    $this->comment(Inspiring::quote());
})->purpose('Display an inspiring quote');

/*
|--------------------------------------------------------------------------
| SIA Scheduled Tasks
|--------------------------------------------------------------------------
*/

// Purge inactive data (RGPD) — run monthly
Schedule::command('sia:purge-inactive')->monthly()->runInBackground();

// Clean failed jobs older than 30 days
Schedule::command('queue:prune-failed --hours=720')->weekly();
