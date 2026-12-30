<?php

namespace App\Providers;

use App\Services\AI\AiProviderService;
use App\Services\AI\ImoleService;
use App\Services\AI\RemakeFaceService;
use App\Services\AI\PromptBuilderService;
use App\Services\Processing\ComicAssemblerService;
use App\Services\Processing\PdfExtractorService;
use App\Services\Processing\PipelineService;
use Illuminate\Support\ServiceProvider;

class AppServiceProvider extends ServiceProvider
{
    public function register(): void
    {
        // AI Services — singletons so config is loaded once
        $this->app->singleton(AiProviderService::class);
        $this->app->singleton(ImoleService::class);
        $this->app->singleton(RemakeFaceService::class);
        $this->app->singleton(PromptBuilderService::class);

        // Processing Services
        $this->app->singleton(PipelineService::class);
        $this->app->singleton(PdfExtractorService::class);
        $this->app->singleton(ComicAssemblerService::class);
    }

    public function boot(): void
    {
        // Enforce HTTPS in production
        if ($this->app->environment('production')) {
            \Illuminate\Support\Facades\URL::forceScheme('https');
        }
    }
}
