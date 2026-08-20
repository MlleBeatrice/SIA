# Story Intelligence Academy (SIA) — Architecture & Design

## 1. Principes Architecturaux

### 1.1 Architecture progressive

L'architecture évolue avec les niveaux du projet :
- **P0** : Pipeline linéaire simple, exécution locale, architecture minimale
- **MVP** : Application web avec backend, stockage, jobs asynchrones
- **Produit** : Architecture distribuée, multi-sorties, scalabilité

### 1.2 Le Knowledge Engine au centre

```
                    PDF
                     │
              Document Processing
                     │
              Knowledge Engine          ← CŒUR DU SYSTÈME
                     │
         Connaissances structurées
                     │
    ┌────────┬───────┼────────┬────────┐
  Manga    Audio    Quiz    Vidéo    ...
```

Le Knowledge Engine est indépendant du format de sortie. Les différentes sorties sont des **consommateurs** de la représentation structurée.

### 1.3 Séparation illustration / texte

```
Image Engine (illustrations seules, sans texte)
         +
Contenu textuel structuré (bulles, formules, définitions)
         │
    Manga Composer (avec système de layout)
         │
  Page finale complète (image + texte physiquement intégré)
```

> Le modèle d'image ne génère JAMAIS le texte pédagogique.
> Le texte n'est JAMAIS livré comme un document séparé.

### 1.4 JSON = représentation interne uniquement

Le JSON circule entre les moteurs comme format d'échange. Il n'est jamais présenté à l'utilisateur final.

### 1.5 AI Provider Abstraction

```
┌─────────────────────────────────────┐
│          Application Code           │
├─────────────────────────────────────┤
│  LLMProvider       ImageProvider    │
│  (abstract)        (abstract)       │
├────────┬───────┬────────┬───────────┤
│ OpenAI │Claude │DALL-E  │ Stable    │
│        │       │        │ Diffusion │
└────────┴───────┴────────┴───────────┘
```

Principes :
- Interface abstraite pour chaque type de fournisseur
- Implémentations concrètes interchangeables
- Configuration par variables d'environnement
- Aucune dépendance directe codée en dur

### 1.6 Data Contracts

Chaque moteur du pipeline a un **schéma d'entrée et de sortie explicitement défini**.

```
PDF Processor
  Entrée : fichier PDF
  Sortie : DocumentStructure (contract)
        │
Knowledge Engine
  Entrée : DocumentStructure
  Sortie : KnowledgeBase (contract)
        │
Story Engine
  Entrée : KnowledgeBase + CharacterBible
  Sortie : Scenario (contract)
        │
Storyboard Engine
  Entrée : Scenario + LayoutRules
  Sortie : Storyboard (contract)
        │
Image Engine
  Entrée : PanelDescription + CharacterBible
  Sortie : Illustration (contract)
        │
Manga Composer
  Entrée : Storyboard + Illustrations + TextContent
  Sortie : MangaPages (contract)
```

Les contrats sont définis AVANT l'implémentation des moteurs.

### 1.7 Architecture simple (P0)

Pour le P0 : **PAS de microservices, Kubernetes, Redis, Celery ou infrastructure distribuée.**

Le P0 est un pipeline Python local qui s'exécute séquentiellement.

---

## 2. Architecture P0 — Proof of Concept

### 2.1 Vue d'ensemble

```
┌─────────────────────────────────────────────────────┐
│                   Pipeline P0                        │
│                                                     │
│  PDF ──→ PDF Processor                              │
│              │                                      │
│              ▼                                      │
│       Knowledge Engine                              │
│              │                                      │
│              ▼                                      │
│        Story Engine ◄── Character Bible             │
│              │                                      │
│              ▼                                      │
│      Storyboard Engine ◄── Layout System            │
│              │                                      │
│              ▼                                      │
│        Image Engine ◄── Character Bible             │
│              │                                      │
│              ▼                                      │
│       Manga Composer ◄── Layout System              │
│              │                                      │
│              ▼                                      │
│         MANGA FINAL                                 │
│   (pages avec texte physiquement intégré)           │
└─────────────────────────────────────────────────────┘
```

### 2.2 Description des moteurs P0

#### PDF Processor
- **Entrée** : Fichier PDF
- **Sortie** : `DocumentStructure` — texte brut + métadonnées de structure (titres, paragraphes, listes, formules détectées avec position/page)
- **Rôle** : Extraction fidèle du contenu avec métadonnées de provenance

#### Knowledge Engine
- **Entrée** : `DocumentStructure`
- **Sortie** : `KnowledgeBase` — représentation structurée des connaissances
- **Rôle** : Identifier et structurer les éléments pédagogiques
- **Éléments identifiés** :
  - Concepts principaux
  - Définitions (source + simplifiée)
  - Formules (avec provenance complète)
  - Exemples
  - Relations entre concepts
  - Hiérarchie pédagogique (prérequis, dépendances)
- **Inclut** : Emplacement pour le profil éducatif (niveau, âge, langue, difficulté, objectif)

#### Story Engine
- **Entrée** : `KnowledgeBase` + `CharacterBible`
- **Sortie** : `Scenario` — scénario narratif avec références pédagogiques
- **Rôle** : Transformer les connaissances en histoire en utilisant les personnages définis
- **Contraintes** :
  - Chaque élément pédagogique critique doit apparaître dans le scénario
  - Peut être présenté sous diverses formes (dialogue, narration, formule, encadré, annotation, visuel)
  - La traçabilité doit être maintenue
  - Les personnages doivent être utilisés de manière cohérente avec leur rôle

#### Storyboard Engine
- **Entrée** : `Scenario` + `LayoutRules`
- **Sortie** : `Storyboard` — description détaillée de chaque case avec layout
- **Rôle** : Découper le scénario en pages et cases
- **Capacités** :
  - Choix de layouts variables selon le rythme narratif et la densité pédagogique
  - Pas de contrainte rigide "4-6 cases par page"
  - Description visuelle de chaque case (personnages avec référence Character Bible, décor, action)
  - Contenu textuel par case (dialogues, narration, formules, définitions)
  - Placement suggéré des éléments
  - Maintien de la traçabilité

#### Image Engine
- **Entrée** : `PanelDescription` + `CharacterBible`
- **Sortie** : `Illustration` — images sans texte
- **Rôle** : Générer les visuels manga
- **Contraintes** :
  - Ne génère PAS le texte
  - Utilise la Character Bible pour maintenir la cohérence visuelle des personnages
  - Utilise l'abstraction ImageProvider

#### Manga Composer
- **Entrée** : `Storyboard` + `Illustrations` + contenu textuel structuré
- **Sortie** : `MangaPages` — pages finales avec texte physiquement intégré
- **Rôle** : Assembler illustrations et texte en pages complètes
- **Système de layout** :
  - Pages avec dimensions configurables
  - Panels avec positions, dimensions, marges
  - Bulles avec positions, dimensions, styles, z-index
  - Encadrés de narration
  - Encadrés de définition
  - Formules rendues (LaTeX/KaTeX)
  - Annotations et titres
  - Gestion du z-index pour la superposition

---

## 3. Character System

### 3.1 Character Bible

Six personnages originaux avec :

| Attribut | Description |
|----------|-------------|
| Identifiant | ID unique du personnage |
| Nom | Nom original (pas de personnage protégé) |
| Apparence physique | Description détaillée pour la génération d'images |
| Personnalité | Traits de caractère, manière de parler |
| Rôle narratif | Fonction dans l'histoire (protagoniste, mentor, rival, etc.) |
| Fonction pédagogique | Rôle dans l'apprentissage (explique, questionne, applique, etc.) |
| Style visuel | Paramètres de référence pour la cohérence |

### 3.2 Structure de données Character

```json
{
  "id": "char_001",
  "name": "...",
  "appearance": {
    "physical": "...",
    "clothing": "...",
    "distinctive_features": "...",
    "expressions_range": ["..."]
  },
  "personality": {
    "traits": ["..."],
    "speech_style": "...",
    "catchphrases": ["..."]
  },
  "narrative_role": "...",
  "pedagogical_function": "...",
  "visual_reference": {
    "description_prompt": "...",
    "style_parameters": {},
    "seed": null
  }
}
```

### 3.3 Character Consistency (Image Engine)

L'Image Engine utilise la Character Bible lors de la génération. Abstractions prévues pour l'évolution :
- Référence visuelle textuelle (P0)
- Image de référence / character sheet (futur)
- Paramètres de style (futur)
- Seed ou mécanisme équivalent selon le fournisseur (futur)

---

## 4. Educational Profile (structure prévisionnelle)

```json
{
  "educational_profile": {
    "school_level": "...",
    "age_range": { "min": 0, "max": 0 },
    "language": "fr",
    "difficulty": "...",
    "pedagogical_objective": "..."
  }
}
```

> Prévu dans l'architecture P0 comme champ optionnel. Implémentation complète dans les versions ultérieures.

---

## 5. Data Contracts — Schémas détaillés

### 5.1 DocumentStructure (PDF Processor → Knowledge Engine)

```json
{
  "metadata": {
    "source_file": "string",
    "page_count": 0,
    "extraction_date": "string"
  },
  "educational_profile": { },
  "content": [
    {
      "type": "heading | paragraph | list | formula | table | image_ref",
      "text": "string",
      "page": 0,
      "position": { "x": 0, "y": 0, "width": 0, "height": 0 },
      "level": 0,
      "children": []
    }
  ]
}
```

### 5.2 KnowledgeBase (Knowledge Engine → Story Engine)

```json
{
  "metadata": {
    "source_file": "string",
    "title": "string",
    "extraction_date": "string"
  },
  "educational_profile": { },
  "knowledge_elements": [
    {
      "id": "ke_XXX",
      "type": "concept | definition | formula | example | relationship",
      "importance": "critical | high | medium | low",
      "content": { },
      "provenance": {
        "page": 0,
        "position": { },
        "original_text": "string"
      }
    }
  ],
  "relationships": [
    { "from": "ke_XXX", "to": "ke_YYY", "type": "string" }
  ]
}
```

**Détail pour type "formula" :**
```json
{
  "id": "ke_002",
  "type": "formula",
  "importance": "critical",
  "content": {
    "expression_text": "F = m × a",
    "expression_latex": "F = m \\times a",
    "variables": [
      { "symbol": "F", "name": "Force", "unit": "Newton (N)", "meaning": "..." }
    ],
    "conditions": "Valable dans un référentiel galiléen",
    "examples": []
  },
  "provenance": {
    "page": 3,
    "position": { "x": 50, "y": 200, "width": 300, "height": 40 },
    "original_text": "F = m × a"
  }
}
```

**Détail pour type "definition" :**
```json
{
  "id": "ke_001",
  "type": "definition",
  "importance": "high",
  "content": {
    "term": "Force",
    "definition_source": "Une force est une interaction...",
    "definition_simplified": "Interaction qui modifie le mouvement d'un objet",
    "key_terms": ["interaction", "mouvement"]
  },
  "provenance": { }
}
```

### 5.3 Scenario (Story Engine → Storyboard Engine)

```json
{
  "title": "string",
  "characters_used": ["char_001", "char_003"],
  "scenes": [
    {
      "id": "scene_XXX",
      "description": "string",
      "dialogues": [
        {
          "character_id": "char_001",
          "text": "string",
          "emotion": "string"
        }
      ],
      "narration": "string",
      "knowledge_refs": ["ke_001", "ke_002"],
      "presentation_forms": {
        "ke_001": "dialogue",
        "ke_002": "formula_display"
      }
    }
  ],
  "coverage_matrix": {
    "ke_001": ["scene_001"],
    "ke_002": ["scene_002", "scene_003"]
  }
}
```

### 5.4 Storyboard (Storyboard Engine → Image Engine + Manga Composer)

```json
{
  "pages": [
    {
      "page_number": 1,
      "layout": {
        "type": "string",
        "columns": 0,
        "rows": 0,
        "custom": false
      },
      "panels": [
        {
          "id": "panel_XXX",
          "position": { "x": 0, "y": 0, "width": 0, "height": 0 },
          "visual_description": "string",
          "characters": [
            { "character_id": "char_001", "expression": "string", "pose": "string" }
          ],
          "background": "string",
          "text_elements": [
            {
              "type": "dialogue | narration | definition | formula | annotation | title",
              "content": "string",
              "character_id": "char_001 | null",
              "position_hint": "top_left | center | bottom_right | ...",
              "style": "string"
            }
          ],
          "knowledge_refs": ["ke_002"]
        }
      ]
    }
  ],
  "coverage_matrix": { }
}
```

### 5.5 MangaPages (Manga Composer → sortie finale)

```json
{
  "pages": [
    {
      "page_number": 1,
      "file_path": "string",
      "format": "png | pdf",
      "dimensions": { "width": 0, "height": 0 },
      "knowledge_refs": ["ke_001", "ke_002"]
    }
  ],
  "export": {
    "pdf_path": "string",
    "image_paths": ["string"]
  },
  "coverage_report": {
    "total_elements": 0,
    "covered_elements": 0,
    "missing_elements": [],
    "coverage_percentage": 0
  }
}
```

---

## 6. Manga Layout System

### 6.1 Principes

Le Manga Composer dispose d'un vrai système de mise en page, pas d'une grille fixe.

### 6.2 Éléments du layout

| Élément | Propriétés |
|---------|-----------|
| Page | dimensions, marges, orientation |
| Panel | position (x, y), dimensions (w, h), bordure, fond |
| Bulle | position, dimensions, style (parole, pensée, cri), pointe vers personnage, z-index |
| Narration | position, dimensions, style (encadré narrateur), z-index |
| Définition | position, dimensions, style (encadré pédagogique), z-index |
| Formule | position, dimensions, rendu LaTeX, z-index |
| Annotation | position, style, z-index |
| Titre | position, style, z-index |

### 6.3 Layouts variables

Le storyboard peut choisir différents layouts selon :
- Le rythme narratif (action rapide → plus de cases petites, explication → cases plus grandes)
- La densité pédagogique (formule complexe → case dédiée plus grande)
- L'impact dramatique (moment clé → case pleine page ou demi-page)

Types de layouts possibles :
- Grille régulière (2×2, 2×3, 3×3)
- Asymétrique (une grande case + plusieurs petites)
- Pleine page (splash page)
- Bande horizontale
- Layout libre (positions absolues)

---

## 7. Choix Technologiques P0

### 7.1 Décisions prises

| Composant | Décision | Justification |
|-----------|----------|---------------|
| Langage principal | Python | Écosystème IA/ML, accessibilité pour débutant, bibliothèques PDF |
| Format d'échange interne | JSON | Simple, lisible, standard |
| Rendu formules | LaTeX/KaTeX (à confirmer pendant P0) | Rendu fiable des mathématiques |
| Config API | Variables d'environnement | Sécurité, simplicité |
| Architecture | Pipeline séquentiel local | Simplicité, budget minimal |

### 7.2 À explorer / décider pendant le P0

| Composant | Options à évaluer | Critères de choix |
|-----------|-------------------|-------------------|
| Extraction PDF | PyPDF2, pdfplumber, PyMuPDF, marker | Qualité extraction, gestion structure, formules, positions |
| LLM (Knowledge/Story/Storyboard) | OpenAI GPT-4, Claude, modèles open-source | Coût, qualité, respect consignes structurées |
| Génération d'images | DALL-E, Stable Diffusion, Midjourney API, Flux | Coût, qualité manga, cohérence de style, character consistency |
| Composition finale | Pillow, Cairo, ReportLab, HTML→PDF | Placement texte, rendu formules, qualité, système de layout |
| Rendu formules dans image | KaTeX→SVG, matplotlib, sympy | Exactitude, intégration dans composition |

> ⚠️ Ces choix ne sont PAS définitifs. Le P0 sert à les valider expérimentalement.

### 7.3 Décisions NON prises (à ne pas présumer)

- Framework frontend spécifique
- Base de données spécifique
- Hébergement cloud spécifique
- Modèle d'image spécifique
- LLM spécifique
- Bibliothèque de composition spécifique
- Structure exacte du projet (dossiers, modules)

---

## 8. Architecture MVP (direction)

> À détailler une fois le P0 validé.

```
┌───────────┐     ┌──────────────┐     ┌───────────────┐
│  Frontend │────▶│   Backend    │────▶│   Pipeline    │
│  (Web)    │◀────│   (API)      │◀────│   (P0 core)   │
└───────────┘     └──────────────┘     └───────────────┘
                         │
                    ┌────┴────┐
                    │   DB    │
                    │ Storage │
                    └─────────┘
```

Éléments à introduire pour le MVP :
- Frontend web (framework à choisir)
- Backend API (FastAPI probable, cohérent avec Python)
- Base de données (pour historique, métadonnées)
- Stockage fichiers (PDFs uploadés, mangas générés)
- Système de jobs asynchrone (pour les générations longues)
- Feedback de progression vers le frontend

---

## 9. Architecture Produit Complet (vision)

> Non détaillée à ce stade. Directions possibles :

- Multi-sorties depuis le Knowledge Engine (manga, audio, quiz, vidéo)
- Architecture plus distribuée si nécessaire
- CDN pour diffusion des contenus
- Analytics
- APIs tierces (TTS, vidéo)
- Potentiellement mobile natif
- Profil éducatif complet avec adaptation du contenu

---

## 10. Contraintes et Risques Identifiés

### 10.1 Contraintes

| Contrainte | Impact |
|------------|--------|
| Budget minimal | Limiter l'usage d'APIs payantes, chercher free tiers |
| Développeuse solo et débutante | Code simple, bien documenté, pas d'over-engineering |
| Exactitude pédagogique | Validation des sorties à chaque étape |
| Formules critiques | Besoin d'un rendu mathématique fiable + provenance |
| Personnages cohérents | Character Bible comme source de vérité |

### 10.2 Risques techniques P0

| Risque | Mitigation possible |
|--------|---------------------|
| LLM hallucine ou déforme les connaissances | Vérification par traçabilité, prompts structurés, couverture |
| Qualité insuffisante des illustrations manga | Tester plusieurs modèles, accepter un niveau "acceptable" pour P0 |
| Incohérence visuelle des personnages entre cases | Character Bible détaillée, tester seeds et références |
| Placement texte/bulles complexe | Système de layout progressif, commencer simple |
| Coût des APIs IA | Utiliser des modèles/tiers gratuits quand possible |
| Extraction PDF imparfaite (tableaux, formules) | Tester avec des PDFs simples d'abord, provenance pour vérification |
| Formules mal rendues | KaTeX/LaTeX comme technologie fiable, tests visuels |
