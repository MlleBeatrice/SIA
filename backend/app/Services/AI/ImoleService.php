<?php

namespace App\Services\AI;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;
use RuntimeException;

/**
 * ImoleService
 *
 * Dedicated, isolated service for all comic image generation via the Imole API.
 * The API key is read exclusively from environment variables via config/services.php.
 * It must never appear in frontend assets, logs, or versioned code.
 *
 * All calls go through this service — retries, error handling, and R2 upload included.
 */
class ImoleService
{
    private string $apiKey;
    private string $baseUrl;
    private array  $retryConfig;

    public function __construct()
    {
        $this->apiKey      = config('services.imole.api_key');
        $this->baseUrl     = config('services.imole.base_url', 'https://api.imole.app/v1');
        $this->retryConfig = config('ai.imole.retry');
    }

    /**
     * Generate a comic panel image from a text prompt.
     * Returns the R2 storage URL of the saved image.
     */
    public function generatePanel(
        string $prompt,
        string $style,
        int    $sceneOrder,
        int    $courseId
    ): string {
        $maxAttempts = $this->retryConfig['max_attempts'];
        $backoffs    = $this->retryConfig['backoff_seconds'];
        $lastException = null;

        for ($attempt = 1; $attempt <= $maxAttempts; $attempt++) {
            try {
                $imageData = $this->callImole($prompt, $style);
                return $this->uploadToR2($imageData, $courseId, $sceneOrder);
            } catch (\Exception $e) {
                $lastException = $e;
                Log::warning("Imole generation attempt {$attempt}/{$maxAttempts} failed", [
                    'course_id'   => $courseId,
                    'scene_order' => $sceneOrder,
                    'error'       => $e->getMessage(),
                ]);

                if ($attempt < $maxAttempts) {
                    $sleepSeconds = $backoffs[$attempt - 1] ?? 30;
                    sleep($sleepSeconds);
                }
            }
        }

        Log::error('Imole image generation failed after all attempts', [
            'course_id'   => $courseId,
            'scene_order' => $sceneOrder,
            'error'       => $lastException?->getMessage(),
        ]);

        throw new RuntimeException(
            "La génération de l'image {$sceneOrder} a échoué. Veuillez relancer la génération."
        );
    }

    // -------------------------------------------------------------------------
    // Private: Imole API call
    // -------------------------------------------------------------------------

    private function callImole(string $prompt, string $style): string
    {
        $styleMap = [
            'cartoon'    => 'cartoon',
            'realistic'  => 'semi-realistic',
            'manga'      => 'manga',
            'minimalist' => 'minimalist',
        ];

        $response = Http::withHeaders([
            'Authorization' => "Bearer {$this->apiKey}",
            'Content-Type'  => 'application/json',
        ])
        ->timeout(config('ai.imole.timeout', 180))
        ->post("{$this->baseUrl}/generate", [
            'prompt' => $prompt,
            'style'  => $styleMap[$style] ?? 'cartoon',
            'width'  => 1024,
            'height' => 768,
            'format' => 'png',
        ]);

        if ($response->failed()) {
            throw new RuntimeException(
                "Imole API error {$response->status()}: " . $response->body()
            );
        }

        $body = $response->json();

        // Handle base64 or URL response from Imole
        if (isset($body['image_base64'])) {
            return base64_decode($body['image_base64']);
        }

        if (isset($body['image_url'])) {
            $imageResponse = Http::timeout(60)->get($body['image_url']);
            if ($imageResponse->failed()) {
                throw new RuntimeException('Impossible de télécharger l\'image générée.');
            }
            return $imageResponse->body();
        }

        throw new RuntimeException('Format de réponse Imole inattendu.');
    }

    // -------------------------------------------------------------------------
    // Private: Upload image binary to Cloudflare R2
    // -------------------------------------------------------------------------

    private function uploadToR2(string $imageData, int $courseId, int $sceneOrder): string
    {
        $path = "comics/{$courseId}/scenes/scene_{$sceneOrder}.png";

        Storage::disk('r2')->put($path, $imageData, [
            'ContentType' => 'image/png',
            'visibility'  => 'public',
        ]);

        return Storage::disk('r2')->url($path);
    }
}
