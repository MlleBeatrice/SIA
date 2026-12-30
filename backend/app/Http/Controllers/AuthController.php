<?php

namespace App\Http\Controllers;

use App\Models\User;
use App\Models\UserSettings;
use App\Models\UserActivity;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Hash;
use Illuminate\Validation\Rules\Password;
use Illuminate\Validation\ValidationException;

class AuthController extends Controller
{
    public function register(Request $request): JsonResponse
    {
        $data = $request->validate([
            'name'     => ['required', 'string', 'max:255'],
            'email'    => ['required', 'string', 'email', 'max:255', 'unique:users'],
            'password' => ['required', 'confirmed', Password::min(8)],
        ]);

        $user = User::create([
            'name'     => $data['name'],
            'email'    => $data['email'],
            'password' => Hash::make($data['password']),
        ]);

        // Create default settings
        UserSettings::create(['user_id' => $user->id]);

        // Track registration
        UserActivity::create([
            'user_id'       => $user->id,
            'activity_type' => 'profile_updated',
            'metadata'      => ['action' => 'registration'],
        ]);

        $token = $user->createToken('sia-app')->plainTextToken;

        return response()->json([
            'user'  => $this->formatUser($user),
            'token' => $token,
        ], 201);
    }

    public function login(Request $request): JsonResponse
    {
        $credentials = $request->validate([
            'email'    => ['required', 'email'],
            'password' => ['required'],
        ]);

        if (! Auth::attempt($credentials)) {
            throw ValidationException::withMessages([
                'email' => ['Identifiants incorrects.'],
            ]);
        }

        $user = Auth::user();
        $user->touchActivity();

        $token = $user->createToken('sia-app')->plainTextToken;

        return response()->json([
            'user'  => $this->formatUser($user->load('settings')),
            'token' => $token,
        ]);
    }

    public function logout(Request $request): JsonResponse
    {
        $request->user()->currentAccessToken()->delete();

        return response()->json(['message' => 'Déconnexion réussie.']);
    }

    public function me(Request $request): JsonResponse
    {
        $user = $request->user()->load('settings');
        $user->touchActivity();

        return response()->json(['user' => $this->formatUser($user)]);
    }

    private function formatUser(User $user): array
    {
        return [
            'id'                    => $user->id,
            'name'                  => $user->name,
            'email'                 => $user->email,
            'role'                  => $user->role,
            'level'                 => $user->level,
            'field_of_study'        => $user->field_of_study,
            'learning_goals'        => $user->learning_goals ?? [],
            'preferred_comic_style' => $user->preferred_comic_style,
            'onboarding_completed'  => $user->onboarding_completed,
            'settings'              => $user->settings,
            'created_at'            => $user->created_at,
        ];
    }
}
