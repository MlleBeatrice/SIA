<?php

namespace App\Services\AI;

use App\Models\User;

/**
 * PromptBuilderService
 *
 * Builds all AI prompts dynamically from the user's learning profile.
 * Prompts are never static — they adapt to level, field of study,
 * learning goals, and preferred comic style.
 */
class PromptBuilderService
{
    // -------------------------------------------------------------------------
    // Summary prompt
    // -------------------------------------------------------------------------

    public function buildSummaryPrompt(string $courseText, User $user): string
    {
        $level = $this->getLevelLabel($user->level);

        return <<<PROMPT
Tu es un assistant pédagogique expert. Résume le cours suivant de manière claire et structurée.

Contraintes :
- Niveau cible : {$level}
- Vocabulaire : {$user->getVocabularyLevel()}
- Conserve TOUTES les notions importantes
- Ne rajoute rien qui ne figure pas dans le cours original
- Longueur cible : {$user->getStoryLength()} mots environ
- Format : paragraphes clairs, sans listes à puces excessives

Cours à résumer :
{$courseText}

Résumé :
PROMPT;
    }

    // -------------------------------------------------------------------------
    // Story prompt
    // -------------------------------------------------------------------------

    public function buildStoryPrompt(string $summary, User $user): string
    {
        $level        = $this->getLevelLabel($user->level);
        $vocabulary   = $user->getVocabularyLevel();
        $targetLength = $user->getStoryLength();
        $fieldHint    = $user->field_of_study
            ? "en {$user->field_of_study}"
            : '';

        $goalsHint = $this->buildGoalsHint($user->learning_goals ?? []);

        return <<<PROMPT
Transforme ce résumé de cours en une histoire pédagogique adaptée à un étudiant de niveau {$level} {$fieldHint}.

Conditions impératives :
- Respecte scrupuleusement les notions du cours, ne contredis rien
- Vocabulaire : {$vocabulary}
- Longueur cible : {$targetLength} mots
- Personnages attachants avec des noms mémorables
- Humour léger et bienveillant
- Le personnage principal incarne la curiosité et la persévérance
- Le conflit vient de la difficulté à comprendre la notion, jamais d'un ennemi extérieur
- L'histoire doit se terminer par une compréhension acquise, jamais par un échec
- Conserve toutes les informations importantes du cours dans la narration
{$goalsHint}

Résumé du cours :
{$summary}

Histoire pédagogique :
PROMPT;
    }

    // -------------------------------------------------------------------------
    // Scene breakdown prompt
    // -------------------------------------------------------------------------

    public function buildSceneBreakdownPrompt(string $story, User $user): string
    {
        $sceneCount = config('ai.prompts.scenes_count', 8);
        $style      = $this->getComicStyleLabel($user->preferred_comic_style);

        return <<<PROMPT
Découpe cette histoire pédagogique en exactement {$sceneCount} scènes pour une bande dessinée.

Pour chaque scène, fournis un objet JSON avec les champs suivants :
- "scene_order": numéro de la scène (1 à {$sceneCount})
- "setting": description du décor (lieu, heure, ambiance)
- "characters": tableau des noms et brèves descriptions des personnages présents
- "dialogue": répliques clés des personnages (format "Personnage : réplique")
- "emotion": émotion dominante de la scène (joie, confusion, découverte, fierté…)
- "visual_description": description visuelle détaillée pour la génération d'image, cohérente avec le style {$style}. Inclure : composition, couleurs dominantes, expressions, éléments symboliques liés au concept du cours.

Réponds UNIQUEMENT avec un tableau JSON valide, sans texte autour.

Histoire :
{$story}

JSON des scènes :
PROMPT;
    }

    // -------------------------------------------------------------------------
    // Image prompt builder (per scene)
    // -------------------------------------------------------------------------

    public function buildImagePrompt(array $scene, User $user): string
    {
        $style      = $this->getComicStyleLabel($user->preferred_comic_style);
        $styleGuide = $this->getStyleGuide($user->preferred_comic_style);

        $characters = is_array($scene['characters'])
            ? implode(', ', $scene['characters'])
            : ($scene['characters'] ?? '');

        return <<<PROMPT
{$styleGuide}

Scene description: {$scene['visual_description']}
Setting: {$scene['setting']}
Characters: {$characters}
Emotion: {$scene['emotion']}
Dialogue hint: {$scene['dialogue']}

Style: {$style} comic panel, educational, vibrant colors, clear composition, suitable for students
Format: Single comic panel, horizontal layout, speech bubble area at bottom
PROMPT;
    }

    // -------------------------------------------------------------------------
    // Quiz prompt
    // -------------------------------------------------------------------------

    public function buildQuizPrompt(string $courseText, User $user): string
    {
        $level         = $this->getLevelLabel($user->level);
        $questionCount = $user->getQuizQuestionsCount();
        $goals         = $user->learning_goals ?? [];
        $questionType  = in_array('exam_prep', $goals)
            ? 'Privilégier des questions d\'application plutôt que de simple mémorisation.'
            : 'Mélanger mémorisation et compréhension.';

        return <<<PROMPT
Génère un quiz de {$questionCount} questions sur ce cours, adapté au niveau {$level}.

{$questionType}

Pour chaque question, fournis un objet JSON avec :
- "question_order": numéro de la question
- "question": texte de la question
- "choices": tableau de 4 objets {"label": "A"|"B"|"C"|"D", "text": "texte du choix"}
- "correct_answer": label de la bonne réponse ("A", "B", "C" ou "D")
- "explanation": explication courte de pourquoi c'est la bonne réponse
- "type": "multiple_choice" | "true_false" | "application"

Contraintes :
- Les mauvaises réponses doivent être plausibles pour un étudiant de niveau {$level}
- Chaque question doit porter sur une notion différente du cours
- Pas de question piège absurde
- Niveau de difficulté cohérent avec {$level}

Réponds UNIQUEMENT avec un tableau JSON valide, sans texte autour.

Cours :
{$courseText}

JSON du quiz :
PROMPT;
    }

    // -------------------------------------------------------------------------
    // Private helpers
    // -------------------------------------------------------------------------

    private function getLevelLabel(string $level): string
    {
        return match($level) {
            'middle_school' => 'collège',
            'high_school'   => 'lycée',
            'university'    => 'université',
            'professional'  => 'professionnel',
            default         => 'lycée',
        };
    }

    private function getComicStyleLabel(string $style): string
    {
        return match($style) {
            'cartoon'   => 'cartoon coloré',
            'realistic' => 'réaliste semi-détaillé',
            'manga'     => 'manga japonais',
            'minimalist'=> 'minimaliste épuré',
            default     => 'cartoon coloré',
        };
    }

    private function getStyleGuide(string $style): string
    {
        return match($style) {
            'cartoon'    => 'Bright, colorful cartoon style. Bold outlines, expressive faces, dynamic poses.',
            'realistic'  => 'Semi-realistic illustration style. Detailed backgrounds, natural proportions.',
            'manga'      => 'Japanese manga style. Large expressive eyes, speed lines, clean ink work.',
            'minimalist' => 'Clean minimalist style. Simple shapes, limited color palette, clear symbolism.',
            default      => 'Colorful educational comic book style.',
        };
    }

    private function buildGoalsHint(array $goals): string
    {
        if (empty($goals)) {
            return '';
        }

        $hints = [];
        if (in_array('exam_prep', $goals)) {
            $hints[] = '- L\'histoire doit souligner les points clés à retenir pour un examen';
        }
        if (in_array('teaching_others', $goals)) {
            $hints[] = '- Utilise des analogies claires qui permettront à l\'étudiant de réexpliquer le concept à d\'autres';
        }
        if (in_array('personal_interest', $goals)) {
            $hints[] = '- Insère des anecdotes fascinantes pour maintenir la curiosité';
        }

        return implode("\n", $hints);
    }
}
