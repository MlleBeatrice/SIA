<?php

namespace App\Services\AI;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;
use RuntimeException;

/**
 * RemakeFaceService
 *
 * Génération des images de BD via la passerelle RemakeFace
 * (API compatible OpenAI : POST /v1/images/generations).
 *
 * La clé API est lue uniquement depuis l'environnement (config/services.php).
 * Elle ne doit jamais apparaître dans le code versionné, les logs ou le frontend.
 *
 * L'URL renvoyée par la passerelle est signée et temporaire : on télécharge donc
 * l'image et on la stocke sur le disque configuré (local "public" par défaut,
 * "r2" en production), puis on renvoie son URL permanente.
 */
class RemakeFaceService
{
    private string $apiKey;
    private string $baseUrl;
    private string $model;
    private string $disk;
    private array  $retryConfig;

    public function __construct()
    {
        $this->apiKey      = (string) config('services.remakeface.api_key');
        $this->baseUrl     = rtrim((string) config('services.remakeface.base_url', 'https://api.shadrakbessanh.me/img/v1'), '/');
        $this->model       = (string) config('services.remakeface.model', 'banana_pro');
        $this->disk        = (string) config('ai.remakeface.disk', 'public');
        $this->retryConfig = config('ai.remakeface.retry');
    }

    /**
     * Génère une illustration de scène à partir d'un prompt.
     * Renvoie l'URL de l'image stockée.
     */
    public function generatePanel(
        string $prompt,
        string $style,
        int    $sceneOrder,
        int    $courseId
    ): string {
        $maxAttempts   = $this->retryConfig['max_attempts'];
        $backoffs      = $this->retryConfig['backoff_seconds'];
        $lastException = null;

        for ($attempt = 1; $attempt <= $maxAttempts; $attempt++) {
            try {
                $imageData = $this->callRemakeFace($prompt, $style);
                return $this->store($imageData, $courseId, $sceneOrder);
            } catch (\Exception $e) {
                $lastException = $e;
                Log::warning("RemakeFace generation attempt {$attempt}/{$maxAttempts} failed", [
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

        Log::error('RemakeFace image generation failed after all attempts', [
            'course_id'   => $courseId,
            'scene_order' => $sceneOrder,
            'error'       => $lastException?->getMessage(),
        ]);

        throw new RuntimeException(
            "La génération de l'image {$sceneOrder} a échoué. Veuillez relancer la génération."
        );
    }

    // -------------------------------------------------------------------------
    // Privé : appel à la passerelle RemakeFace
    // -------------------------------------------------------------------------

    private function callRemakeFace(string $prompt, string $style): string
    {
        // La passerelle ne prend pas de paramètre "style" : on l'intègre au prompt.
        $styleMap = [
            'cartoon'    => 'cartoon comic style',
            'realistic'  => 'semi-realistic illustration style',
            'manga'      => 'manga comic style',
            'minimalist' => 'minimalist flat illustration style',
        ];
        $styleHint   = $styleMap[$style] ?? 'cartoon comic style';
        $finalPrompt = trim($prompt) . ', ' . $styleHint;

        $response = Http::withHeaders([
            'Authorization' => "Bearer {$this->apiKey}",
            'Content-Type'  => 'application/json',
        ])
        ->withOptions(['verify' => config('ai.ca_bundle', true)])
        ->timeout(config('ai.remakeface.timeout', 180))
        ->post("{$this->baseUrl}/images/generations", [
            'model'           => $this->model,
            'prompt'          => $finalPrompt,
            'size'            => config('ai.remakeface.size', '1024x1024'),
            'n'               => 1,
            'response_format' => 'url',
        ]);

        if ($response->failed()) {
            throw new RuntimeException(
                "RemakeFace API error {$response->status()}: " . $response->body()
            );
        }

        $body = $response->json();
        $url  = $body['data'][0]['url'] ?? null;

        if (! $url) {
            throw new RuntimeException('Format de réponse RemakeFace inattendu.');
        }

        // L'URL est signée et temporaire : on télécharge tout de suite.
        $imageResponse = Http::withOptions(['verify' => config('ai.ca_bundle', true)])->timeout(60)->get($url);
        if ($imageResponse->failed()) {
            throw new RuntimeException("Impossible de télécharger l'image générée.");
        }

        return $imageResponse->body();
    }

    // -------------------------------------------------------------------------
    // Privé : stockage de l'image (local "public" ou "r2")
    // -------------------------------------------------------------------------

    private function store(string $imageData, int $courseId, int $sceneOrder): string
    {
        $path = "comics/{$courseId}/scenes/scene_{$sceneOrder}.webp";

        Storage::disk($this->disk)->put($path, $imageData, [
            'ContentType' => 'image/webp',
            'visibility'  => 'public',
        ]);

        return Storage::disk($this->disk)->url($path);
    }
}
