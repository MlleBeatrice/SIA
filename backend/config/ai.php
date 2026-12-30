<?php

return [

    /*
    |--------------------------------------------------------------------------
    | AI Provider Configuration
    |--------------------------------------------------------------------------
    |
    | Configuration for all AI providers used by SIA.
    | The AiProviderService abstracts the provider so it can be swapped
    | without touching the rest of the application.
    |
    */

    'default_provider' => 'groq',

    'providers' => [

        'groq' => [
            'api_key'  => env('GROQ_API_KEY'),
            'base_url' => env('GROQ_BASE_URL', 'https://api.groq.com/openai/v1'),
            'model'    => env('GROQ_MODEL', 'llama-3.1-70b-versatile'),
            'fallback_model' => 'llama-3.1-8b-instant',
            'timeout'  => 120,
        ],

    ],

    /*
    |--------------------------------------------------------------------------
    | Retry Policy
    |--------------------------------------------------------------------------
    |
    | Explicit retry policy for AI and Imole API calls.
    | On final failure the job moves to "failed" status in processing_jobs
    | and the user is notified via Reverb (never a raw technical message).
    |
    */

    'retry' => [
        'max_attempts'    => 3,
        'backoff_seconds' => [5, 30, 120],
        'fallback_model'  => 'llama-3.1-8b-instant',
    ],

    'notification' => [
        'on_failure' => 'reverb',
        'on_success' => 'reverb',
    ],

    /*
    |--------------------------------------------------------------------------
    | Imole Image Generation
    |--------------------------------------------------------------------------
    */

    'imole' => [
        'api_key'  => env('IMOLE_API_KEY'),
        'base_url' => env('IMOLE_BASE_URL', 'https://api.imole.app/v1'),
        'timeout'  => 180,
        'retry' => [
            'max_attempts'    => 3,
            'backoff_seconds' => [10, 60, 180],
        ],
    ],

    /*
    |--------------------------------------------------------------------------
    | RemakeFace Image Generation (fournisseur principal des images de BD)
    |--------------------------------------------------------------------------
    */

    // Paquet de certificats SSL (Windows : PHP n'en a pas par défaut).
    // Laisser vide sous Linux/macOS pour utiliser la vérification standard.
    'ca_bundle' => env('CA_BUNDLE_PATH') ?: true,

    'remakeface' => [
        'timeout' => 180,
        'size'    => env('REMAKEFACE_SIZE', '1024x1024'),
        // Disque de stockage des images : "public" en local, "r2" en production.
        'disk'    => env('REMAKEFACE_DISK', 'public'),
        'retry' => [
            'max_attempts'    => 3,
            'backoff_seconds' => [10, 60, 180],
        ],
    ],

    /*
    |--------------------------------------------------------------------------
    | Pipeline Prompt Settings
    |--------------------------------------------------------------------------
    */

    'prompts' => [
        'story_length' => [
            'middle_school' => 300,
            'high_school'   => 500,
            'university'    => 800,
            'professional'  => 1000,
        ],
        'quiz_questions' => [
            'middle_school' => 5,
            'high_school'   => 10,
            'university'    => 15,
            'professional'  => 15,
        ],
        'scenes_count' => 8,
    ],

];
