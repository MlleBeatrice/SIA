<?php

return [

    /*
    |--------------------------------------------------------------------------
    | Third Party Services
    |--------------------------------------------------------------------------
    */

    'postmark' => [
        'token' => env('POSTMARK_TOKEN'),
    ],

    'ses' => [
        'key'    => env('AWS_ACCESS_KEY_ID'),
        'secret' => env('AWS_SECRET_ACCESS_KEY'),
        'region' => env('AWS_DEFAULT_REGION', 'us-east-1'),
    ],

    'resend' => [
        'key' => env('RESEND_KEY'),
    ],

    'slack' => [
        'notifications' => [
            'bot_user_oauth_token' => env('SLACK_BOT_USER_OAUTH_TOKEN'),
            'channel'              => env('SLACK_BOT_USER_DEFAULT_CHANNEL'),
        ],
    ],

    /*
    |--------------------------------------------------------------------------
    | Groq AI Service
    |--------------------------------------------------------------------------
    |
    | Used for all text generation (summary, story, scene breakdown, quiz).
    | Key is read exclusively from the environment — never hardcoded.
    |
    */

    'groq' => [
        'api_key'  => env('GROQ_API_KEY'),
        'base_url' => env('GROQ_BASE_URL', 'https://api.groq.com/openai/v1'),
        'model'    => env('GROQ_MODEL', 'llama-3.3-70b-versatile'),
    ],

    /*
    |--------------------------------------------------------------------------
    | Imole Image Generation Service
    |--------------------------------------------------------------------------
    |
    | Used exclusively for comic panel image generation.
    | The API key is stored in .env only and read here via env().
    | It must never appear in versioned code, frontend assets, or logs.
    |
    */

    'imole' => [
        'api_key'  => env('IMOLE_API_KEY'),
        'base_url' => env('IMOLE_BASE_URL', 'https://api.imole.app/v1'),
    ],

    'remakeface' => [
        'api_key'  => env('REMAKEFACE_API_KEY'),
        'base_url' => env('REMAKEFACE_BASE_URL', 'https://api.shadrakbessanh.me/img/v1'),
        'model'    => env('REMAKEFACE_MODEL', 'banana_pro'),
    ],

    /*
    |--------------------------------------------------------------------------
    | Cloudflare R2 Storage
    |--------------------------------------------------------------------------
    */

    'r2' => [
        'account_id' => env('R2_ACCOUNT_ID'),
        'access_key' => env('R2_ACCESS_KEY_ID'),
        'secret_key' => env('R2_SECRET_ACCESS_KEY'),
        'bucket'     => env('R2_BUCKET', 'sia-storage'),
        'url'        => env('R2_URL'),
        'endpoint'   => env('R2_ENDPOINT'),
    ],

];
