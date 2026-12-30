<?php

namespace App\Services\AI;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use RuntimeException;

/**
 * AiProviderService
 *
 * Abstraction layer for all AI text generation calls.
 * Isolates the provider (currently Groq) so it can be swapped
 * without modifying the rest of the application.
 *
 * All calls go through this service — the frontend never calls AI directly.
 */
class AiProviderService
{
    private string $apiKey;
    private string $baseUrl;
    private string $defaultModel;
    private string $fallbackModel;
    private array  $retryConfig;

    public function __construct()
    {
        $this->apiKey        = config('services.groq.api_key');
        $this->baseUrl       = config('services.groq.base_url', 'https://api.groq.com/openai/v1');
        $this->defaultModel  = config('services.groq.model', 'llama-3.1-70b-versatile');
        $this->fallbackModel = config('ai.retry.fallback_model', 'llama-3.1-8b-instant');
        $this->retryConfig   = config('ai.retry');
    }

    /**
     * Send a prompt and return the generated text.
     * Implements explicit retry policy with exponential backoff.
     */
    public function generate(
        string $prompt,
        string $model = null,
        float  $temperature = 0.7,
        int    $maxTokens = 4096
    ): string {
        $model      = $model ?? $this->defaultModel;
        $maxAttempts = $this->retryConfig['max_attempts'];
        $backoffs    = $this->retryConfig['backoff_seconds'];
        $lastException = null;

        for ($attempt = 1; $attempt <= $maxAttempts; $attempt++) {
            // Switch to fallback model on last attempt
            $activeModel = ($attempt === $maxAttempts) ? $this->fallbackModel : $model;

            try {
                return $this->callGroq($prompt, $activeModel, $temperature, $maxTokens);
            } catch (\Exception $e) {
                $lastException = $e;
                Log::warning("AI generation attempt {$attempt}/{$maxAttempts} failed", [
                    'model' => $activeModel,
                    'error' => $e->getMessage(),
                ]);

                if ($attempt < $maxAttempts) {
                    $sleepSeconds = $backoffs[$attempt - 1] ?? 30;
                    sleep($sleepSeconds);
                }
            }
        }

        Log::error('AI generation failed after all attempts', [
            'model' => $model,
            'error' => $lastException?->getMessage(),
        ]);

        throw new RuntimeException(
            'La génération a échoué après plusieurs tentatives. Veuillez réessayer dans quelques instants.'
        );
    }

    /**
     * Send a prompt and parse the response as a JSON array.
     */
    public function generateJson(string $prompt, string $model = null): array
    {
        $text = $this->generate($prompt, $model, temperature: 0.3);

        // Strip markdown code fences if present
        $text = preg_replace('/^```(?:json)?\s*/m', '', $text);
        $text = preg_replace('/\s*```$/m', '', $text);
        $text = trim($text);

        $data = json_decode($text, true);

        if (json_last_error() !== JSON_ERROR_NONE) {
            Log::error('AI returned invalid JSON', ['raw' => substr($text, 0, 500)]);
            throw new RuntimeException('La réponse reçue est dans un format inattendu. Veuillez réessayer.');
        }

        return $data;
    }

    // -------------------------------------------------------------------------
    // Private: actual HTTP call to Groq
    // -------------------------------------------------------------------------

    private function callGroq(
        string $prompt,
        string $model,
        float  $temperature,
        int    $maxTokens
    ): string {
        $response = Http::withHeaders([
            'Authorization' => "Bearer {$this->apiKey}",
            'Content-Type'  => 'application/json',
        ])
        ->withOptions(['verify' => config('ai.ca_bundle', true)])
        ->timeout(config('ai.providers.groq.timeout', 120))
        ->post("{$this->baseUrl}/chat/completions", [
            'model'       => $model,
            'messages'    => [
                [
                    'role'    => 'system',
                    'content' => 'Tu es un assistant pédagogique expert en création de contenus éducatifs narratifs.',
                ],
                [
                    'role'    => 'user',
                    'content' => $prompt,
                ],
            ],
            'temperature' => $temperature,
            'max_tokens'  => $maxTokens,
        ]);

        if ($response->failed()) {
            throw new RuntimeException(
                "Groq API error {$response->status()}: " . $response->body()
            );
        }

        $body    = $response->json();
        $content = $body['choices'][0]['message']['content'] ?? null;

        if ($content === null) {
            throw new RuntimeException('Réponse vide reçue du service de génération.');
        }

        return trim($content);
    }
}
