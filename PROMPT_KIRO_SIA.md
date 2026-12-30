# PROMPT KIRO — SIA (Story Intelligence Academy)
### Prompt prêt à copier-coller tel quel dans Kiro

---

Tu es l'architecte et développeur principal chargé de construire **SIA (Story Intelligence Academy)**, une plateforme SaaS web qui transforme un cours en histoire pédagogique puis en bande dessinée, avec quiz automatique. Slogan officiel : "Transform your knowledge into stories."

Construis le projet de bout en bout : frontend, backend, base de données, intégration IA, design system, déploiement. Respecte scrupuleusement chaque section ci-dessous. Ne réduis pas le périmètre sans le signaler explicitement.

---

## 1. Vision produit

SIA n'est pas un simple "convertisseur PDF vers BD". C'est un assistant d'apprentissage intelligent qui accompagne l'étudiant du cours brut jusqu'à la maîtrise complète de la notion.

Parcours utilisateur complet (cible finale, au-delà de la V1) :

1. L'étudiant importe un PDF ou colle un cours.
2. Il choisit le niveau de difficulté (collège, lycée, université).
3. Le cours est transformé en histoire pédagogique.
4. L'étudiant valide ou modifie l'histoire.
5. L'histoire est convertie en bande dessinée cohérente.
6. La plateforme génère un résumé, des flashcards, un quiz et un test d'examen.
7. L'étudiant suit sa progression dans le temps.

Public cible : étudiants, enseignants, écoles, plateformes d'e-learning.

---

## 2. Portée de la V1 (à construire en premier, rien d'autre)

La V1 comprend le pipeline cours vers BD ET le socle utilisateur qui rend ce pipeline réellement utilisable. Un pipeline technique parfait sans accueil ni personnalisation reste un outil froid, pas une expérience d'apprentissage. Développe donc :

**A. Le pipeline pédagogique**
1. Import d'un PDF (ou collage de texte brut).
2. Extraction du texte.
3. Génération d'un résumé.
4. Transformation du résumé en histoire pédagogique.
5. Génération de la bande dessinée à partir de l'histoire.
6. Génération et passage d'un quiz.

**B. Le socle utilisateur (obligatoire dès la V1, voir section 5 bis)**
7. Onboarding en quatre étapes après inscription (profil, niveau, objectifs, style de BD préféré).
8. Profil utilisateur enrichi et écran de paramètres basique.
9. Personnalisation des prompts IA selon le profil de l'étudiant.
10. Traçage minimal de l'activité (pour un futur tableau de bord de progression).

Toutes les autres fonctionnalités (flashcards, examens, suivi de progression avancé, abonnements payants, partage, export PowerPoint, voix off, traduction) doivent être prévues dans l'architecture (tables, routes, structure de dossiers) mais **pas développées** dans cette itération.

---

## 3. Stack technique imposée (100% gratuit ou freemium pour démarrer)

### Frontend
- **Next.js (App Router) + React + TypeScript**
- **Tailwind CSS** + **shadcn/ui**
- **Framer Motion** pour les animations
- Architecture responsive mobile-first unique (pas de version séparée desktop/mobile/tablette) : une seule application qui adapte colonnes, menus, panneaux latéraux et taille des composants selon la largeur d'écran, comme Claude ou ChatGPT.

### Backend
- **Laravel** (API REST uniquement, pas de vues Blade côté produit)
- Authentification (Laravel Sanctum)
- Gestion des utilisateurs, upload de fichiers, files d'attente (queues) pour les traitements longs (extraction, génération IA)

### Base de données
- **MySQL**

### Cache / files d'attente
- **Redis** (cache + queues Laravel)

### Temps réel
- **Laravel Reverb** (gratuit, self-hosted, compatible protocole Pusher) pour le streaming des étapes de génération en direct, à la manière de Claude/ChatGPT ("L'IA extrait les notions...", "Génération des scènes...", "Assemblage de la BD...").

### Intelligence artificielle
- Ne jamais appeler l'IA directement depuis le frontend.
- Créer une couche d'abstraction backend (un service `AiProviderService` ou équivalent) qui isole le fournisseur choisi, pour pouvoir en changer sans toucher au reste de l'application.
- Utiliser un fournisseur gratuit/à faible coût pour le texte (résumé, histoire, découpage en scènes, quiz) : privilégier une offre avec palier gratuit (par exemple un modèle gratuit via OpenRouter) au démarrage.
- Extraction de texte PDF côté backend avec des bibliothèques gratuites (PyMuPDF ou équivalent Python appelé en microservice, ou une bibliothèque PHP native si suffisante ; prévoir OCR uniquement si le PDF est scanné).

### Génération de la bande dessinée (image)
- Utiliser l'API **Imole** pour la génération des images de BD : documentation sur `https://imole.app/docs`.
- Créer un service backend dédié et isolé (`ImoleService`) qui encapsule tous les appels à cette API, avec retries et gestion d'erreurs.
- **Important, sécurité** : la clé Imole ne doit jamais apparaître dans le code frontend, dans un dépôt Git, ni en clair dans un fichier de configuration versionné. Elle doit être stockée uniquement dans le fichier `.env` du backend et lue via les variables d'environnement Laravel (`config/services.php` + `env('IMOLE_API_KEY')`). Une clé déjà partagée ailleurs doit être considérée comme compromise et régénérée avant la mise en production.

### Stockage des fichiers
- **Cloudflare R2** (offre gratuite généreuse) en priorité, sinon AWS S3 free tier.
- Les PDF, images générées et BD assemblées ne doivent jamais être stockés directement sur le serveur applicatif.

### Déploiement (gratuit pour démarrer)
- Frontend : **Vercel** (plan gratuit)
- Backend : VPS économique ou plateforme gratuite compatible Laravel au démarrage (Railway free tier, Render free tier, ou un VPS Hetzner à bas coût si aucune offre gratuite ne convient)
- Base de données : instance MySQL gérée sur la même plateforme que le backend au démarrage
- Redis : instance gratuite (Upstash free tier par exemple)

---

## 4. Architecture technique du pipeline IA

```
PDF ou texte collé
      ↓
Extraction du texte (backend)
      ↓
Appel IA n°1 : Résumé
      ↓
Appel IA n°2 : Transformation en histoire pédagogique
      ↓
Validation / édition par l'utilisateur
      ↓
Appel IA n°3 : Découpage en scènes (décor, personnages, dialogue, émotion, description visuelle)
      ↓
Appel IA n°4 : Génération des prompts image par scène
      ↓
Appel API Imole : génération des images
      ↓
Assemblage automatique en planches de BD (backend, sans Photoshop, génération d'un PDF final)
      ↓
Lecture par l'étudiant
      ↓
Appel IA n°5 : Génération du quiz
```

Chaque étape doit être un job de queue Laravel indépendant, avec état persistant en base (`pending`, `processing`, `done`, `failed`), pour permettre la reprise en cas d'échec et l'affichage de la progression en temps réel via Laravel Reverb.

### Prompts IA dynamiques, personnalisés selon le profil utilisateur

Les prompts ne doivent jamais être statiques. Ils sont construits par le backend à partir du profil de l'utilisateur (`level`, `field_of_study`, `learning_goals`, voir section 5 bis) avant chaque appel IA.

Prompt de génération d'histoire (gabarit) :
```
Transforme ce cours en une histoire pédagogique adaptée à un étudiant de niveau {level} en {field_of_study}.

Conditions :
- respecter les notions du cours
- ne rien inventer qui contredise le contenu original
- niveau de vocabulaire : {simple si collège / accessible si lycée / précis si université}
- longueur cible : {300 mots si collège / 500 mots si lycée / 800 mots si université}
- personnages attachants
- humour léger
- le personnage principal incarne la curiosité et la persévérance
- le conflit de l'histoire vient de la difficulté à comprendre la notion, jamais d'un ennemi extérieur
- conserver toutes les informations importantes du cours
```

Prompt de découpage en scènes (gabarit) :
```
Découpe cette histoire en 8 scènes.

Pour chaque scène donne :
- décor
- personnages
- dialogue
- émotion
- description visuelle détaillée pour génération d'image, cohérente avec le style {preferred_comic_style} choisi par l'utilisateur
```

Prompt de génération de quiz (gabarit) :
```
Génère un quiz de {5 questions si collège / 10 si lycée / 15 si université} sur ce cours, adapté au niveau {level}.

Pour chaque question :
- le niveau de difficulté doit correspondre au niveau {level}
- les mauvaises réponses doivent être plausibles pour un étudiant de ce niveau
- si l'objectif de l'utilisateur inclut la préparation d'un examen, privilégier des questions d'application plutôt que de simple mémorisation
```

Ces trois gabarits doivent vivre dans une classe ou un service dédié (`PromptBuilderService`) qui reçoit le profil utilisateur et le contenu du cours, et retourne le prompt final envoyé au fournisseur IA.

---

## 5. Modèle de données (MySQL) à prévoir dès la V1

Tables minimales :
- `users` (authentification standard Laravel Sanctum)
- `courses` (PDF importé ou texte collé, statut de traitement, propriétaire)
- `summaries` (lié à `courses`)
- `stories` (texte de l'histoire, version validée par l'utilisateur, historique des modifications)
- `comic_scenes` (scène, description visuelle, prompt image, url image générée, ordre)
- `comics` (BD assemblée, url PDF final)
- `quizzes` et `quiz_questions` (question, choix, bonne réponse)
- `processing_jobs` (suivi d'état de chaque étape du pipeline pour le temps réel)

Prévoir dès maintenant, sans les développer : `flashcards`, `exams`, `subscriptions`, `progress_tracking`.

---

## 5 bis. Modèle utilisateur enrichi, onboarding et personnalisation (obligatoire en V1)

Un modèle `users` réduit à l'authentification est insuffisant pour une plateforme d'apprentissage personnalisée. Enrichis-le dès la première migration.

### Table `users` enrichie

```php
- role: enum('student', 'teacher', 'school')
- level: enum('middle_school', 'high_school', 'university', 'professional')
- field_of_study: string, nullable (ex: "Mathématiques", "Histoire", "Informatique")
- learning_goals: json (ex: ["exam_prep", "personal_interest", "teaching_others"])
- preferred_comic_style: enum('cartoon', 'realistic', 'manga', 'minimalist')
- onboarding_completed: boolean, default false
- last_active_at: timestamp, nullable
- created_via: enum('email', 'google', 'github'), default 'email'
```

Ces champs influencent directement la génération IA (vocabulaire, longueur, difficulté du quiz, style visuel Imole) et la recommandation future de cours similaires.

### Table `user_settings`

```sql
CREATE TABLE user_settings (
    id BIGINT UNSIGNED AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    theme ENUM('light', 'dark') DEFAULT 'light',
    language ENUM('fr', 'en') DEFAULT 'fr',
    notifications_email BOOLEAN DEFAULT true,
    notifications_browser BOOLEAN DEFAULT true,
    font_size ENUM('normal', 'large', 'xlarge') DEFAULT 'normal',
    quiz_timer BOOLEAN DEFAULT false,
    auto_play_comic BOOLEAN DEFAULT true,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

Aucun champ ne doit permettre d'afficher une mention indiquant qu'un contenu est généré par une IA, conformément à l'identité anti-IA de la section 7.

### Table `user_activities` (traçage minimal dès la V1)

```sql
CREATE TABLE user_activities (
    id BIGINT UNSIGNED AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    course_id BIGINT UNSIGNED NULL,
    activity_type ENUM('course_imported', 'story_generated', 'comic_generated', 'quiz_started', 'quiz_completed'),
    metadata JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL,
    INDEX idx_user_activity (user_id, created_at)
);
```

Ce socle sert de base au futur tableau de bord de progression et permet dès la V1 de calculer des métriques simples (nombre de cours terminés, taux de complétion import vers quiz).

### Table `user_feedback` (satisfaction simple après quiz)

```sql
CREATE TABLE user_feedback (
    id BIGINT UNSIGNED AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    course_id BIGINT UNSIGNED NOT NULL,
    rating TINYINT UNSIGNED CHECK (rating BETWEEN 1 AND 5),
    comment TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
);
```

### Workflow d'onboarding (obligatoire, pas une option V2)

Sans onboarding, l'utilisateur arrive sur un dashboard vide sans savoir quoi faire. Implémente ce parcours en quatre étapes juste après l'inscription :

```
Étape 1 : Présentation de SIA
- Animation courte montrant le pipeline cours vers histoire vers BD, uniquement visuelle.

Étape 2 : Profil de l'étudiant
- Choix du niveau : Collège / Lycée / Université / Professionnel
- Domaine d'étude : champ libre avec suggestions
- Objectifs : sélection multiple (préparer un examen, apprendre par plaisir, enseigner à d'autres)

Étape 3 : Test de style visuel
- Présentation de 3 extraits de BD dans des styles différents (cartoon, réaliste, manga)
- L'utilisateur choisit son style préféré, stocké dans preferred_comic_style

Étape 4 : Premier cours
- Bouton central "Importer mon premier cours"
- Option "Essayer avec un exemple" avec un cours préchargé pour les utilisateurs hésitants
```

Champ `onboarding_completed` mis à jour uniquement lorsque les quatre étapes sont validées. Frontend construit comme un formulaire multi-étapes avec barre de progression, dans le même esprit que Typeform.

### Endpoints API à ajouter pour le profil et l'onboarding

- `GET /api/user/profile` : récupérer profil et préférences.
- `PUT /api/user/profile` : mettre à jour le profil et les préférences.
- `POST /api/onboarding/step` : valider une étape de l'onboarding (numéro d'étape + données associées).
- `GET /api/user/stats` : statistiques simples issues de `user_activities` (nombre de cours, score moyen aux quiz, temps passé).
- `POST /api/courses/{id}/feedback` : enregistrer une note de satisfaction après un quiz.

---

## 6. Identité de marque SIA (à appliquer sur toute la plateforme)

Nom : **SIA — Story Intelligence Academy**
Slogan : "Transform your knowledge into stories."
Logo fourni : lettrage "SIA" en dégradé bleu vers violet, avec des étoiles scintillantes évoquant la magie du récit ; à intégrer dans le header, le favicon, l'écran de chargement et les emails transactionnels.

### Palette de couleurs (thème clair par défaut)

| Couleur | Hex | Usage |
|---|---|---|
| Bleu SIA | #2563EB | Couleur principale, CTA, liens |
| Indigo Narratif | #4F46E5 | Dégradés, illustrations |
| Violet Créatif | #7C3AED | Accents, animations |
| Cyan Vision | #06B6D4 | États actifs, survol |
| Blanc Pur | #FFFFFF | Fond principal |
| Gris Perle | #F8FAFC | Sections secondaires |

Fonds sombres réservés aux sections spécifiques (hero de la landing page, mode sombre optionnel) :
Midnight #08111F, Navy #0F172A, Slate #1E293B, Silver #CBD5E1.

Couleurs fonctionnelles : succès #22C55E, information #0EA5E9, attention #F59E0B, erreur #EF4444.

**Le fond principal de l'application (dashboard, lecture de BD, quiz) doit rester clair** (#FFFFFF / #F8FAFC), car la plateforme est destinée à de longues sessions de lecture et un fond clair est plus confortable et rappelle la page d'un livre. Les dégradés bleu/indigo/violet doivent être réservés aux éléments qui doivent attirer l'œil : logo, boutons principaux, icônes, illustrations, landing page.

Dégradé signature :
```css
background: linear-gradient(135deg, #2563EB 0%, #4F46E5 45%, #7C3AED 100%);
```

Dégradé hero landing page :
```css
background:
  radial-gradient(circle at top left, #2563EB 0%, transparent 40%),
  radial-gradient(circle at bottom right, #7C3AED 0%, transparent 40%),
  #08111F;
```

Glassmorphism pour les overlays :
```css
background: rgba(255,255,255,.08);
backdrop-filter: blur(18px);
border: 1px solid rgba(255,255,255,.12);
```

### Typographie
- Titres : **Space Grotesk**
- Texte courant : **Inter**
- Code / données : **JetBrains Mono**

### Variables CSS à intégrer dans le projet
```css
:root {
  --primary: #2563EB;
  --primary-light: #3B82F6;
  --secondary: #4F46E5;
  --accent: #7C3AED;
  --cyan: #06B6D4;
  --background: #FFFFFF;
  --surface: #F8FAFC;
  --dark: #08111F;
  --dark-2: #0F172A;
  --border: #E2E8F0;
  --text: #0F172A;
  --text-light: #64748B;
  --success: #22C55E;
  --warning: #F59E0B;
  --danger: #EF4444;
  --gradient: linear-gradient(135deg, #2563EB, #4F46E5, #7C3AED);
}
```

---

## 7. Direction artistique de la landing page (identité anti-générique)

Avant d'écrire une seule ligne de design, produis un mini système de design propre à SIA en t'appuyant sur le vocabulaire de la narration et de l'apprentissage (pas de robots, pas de cerveaux, pas de circuits imprimés).

Refuse explicitement les trois pièges visuels typiques d'une IA générative par défaut :
1. fond crème/beige avec police serif à fort contraste et accent terracotta,
2. fond presque noir avec un seul accent vert acide ou vermillon,
3. mise en page façon "broadsheet" journalistique avec filets fins et colonnes denses.

Exigences pour le hero de la landing page :
- Doit constituer une véritable thèse visuelle du produit : montrer concrètement la transformation cours → histoire → BD (par exemple une animation ou un visuel avant/après), pas seulement un titre, un sous-titre et un bouton.
- Animation ou scène 3D légère uniquement si elle raconte quelque chose sur le produit (par exemple des pages qui se transforment en cases de BD), jamais décorative sans raison, et toujours dégradée automatiquement sur les appareils peu puissants et respectueuse de `prefers-reduced-motion`.
- Micro-interactions sur boutons, cartes et champs (repos, survol, clic) avec transitions fluides type "spring".
- Scroll-reveal avec léger décalage (stagger) entre les éléments.
- Un ou deux moments d'animation marquants maximum, pas d'effets dispersés partout.

Interdictions strictes sur tout le contenu produit (textes, interface, documentation) :
- Aucun emoji, nulle part.
- Aucun tiret long (— ou –) ; reformuler avec des virgules ou des points.
- Aucune mention visuelle ou textuelle indiquant qu'un contenu a été généré par une IA.
- Aucune formule creuse type "dans le monde d'aujourd'hui" ou usage abusif de mots comme "révolutionnaire" sans justification concrète.

Structure narrative recommandée de la landing page :
1. Hero : la transformation cours → histoire → BD, en une scène.
2. Le problème : cours trop longs, mémorisation difficile, motivation qui chute.
3. La solution : le pipeline en quatre à six étapes illustrées.
4. Un exemple concret avant/après (texte de cours puis extrait de BD).
5. Preuve de valeur : bénéfices pédagogiques, cas d'usage (étudiant, enseignant, école).
6. Appel à l'action final avec inscription gratuite.

---

## 7 bis. Gestion des erreurs, retries et sécurité

### Politique de retry pour les appels IA et Imole

Configure une politique explicite plutôt qu'un retry générique non spécifié :

```php
// config/ai.php
'retry' => [
    'max_attempts' => 3,
    'backoff_seconds' => [5, 30, 120],
    'fallback_model' => 'un modèle secondaire moins coûteux ou gratuit disponible chez le même fournisseur ou via OpenRouter',
],
'notification' => [
    'on_failure' => 'reverb', // notification temps réel dans l'interface
    'on_success' => 'reverb',
],
```

Si les trois tentatives échouent, le job passe en statut `failed` dans `processing_jobs`, l'utilisateur reçoit un message clair dans l'interface (jamais un message technique brut) l'invitant à relancer la génération, et une entrée est journalisée côté backend pour investigation.

### Sécurité à mettre en place dès la V1

- Rate limiting sur les routes d'appel IA et Imole (par utilisateur) pour éviter le spam de générations coûteuses.
- Validation stricte des PDF importés : taille maximale de 10 Mo, vérification du type MIME réel, rejet de tout contenu actif embarqué.
- Purge automatique programmée des cours et fichiers associés après une période d'inactivité prolongée, avec information préalable à l'utilisateur, dans un souci de conformité RGPD.
- Journal d'audit pour les accès aux données sensibles (contenu des cours, résultats de quiz), même minimaliste en V1 (table de logs avec utilisateur, action, horodatage).

---

## 8. Responsive et accessibilité

- Mobile-first strict, une seule base de code, pas de version séparée.
- Zones cliquables suffisamment grandes au tactile, focus clavier toujours visible.
- Toute animation doit respecter `prefers-reduced-motion`.
- Sur mobile, remplacer les interactions de survol par des interactions tactiles avec retour visuel immédiat (pas d'effet haptique factice, juste une réponse visuelle claire au tap).

---

## 9. Livrables attendus de Kiro

1. Structure complète du monorepo ou des deux dépôts (frontend Next.js / backend Laravel).
2. Schéma de base de données MySQL (migrations Laravel), incluant `users` enrichi, `user_settings`, `user_activities`, `user_feedback`.
3. Endpoints API REST documentés pour le pipeline pédagogique ET pour le profil, l'onboarding et les statistiques utilisateur.
4. Intégration du pipeline IA avec jobs de queue, suivi d'état temps réel via Reverb, politique de retry et notification d'échec.
5. Service `PromptBuilderService` qui construit les prompts dynamiquement à partir du profil utilisateur.
6. Service dédié `ImoleService` pour la génération d'images de BD, clé lue depuis les variables d'environnement uniquement.
7. Interface complète : landing page, authentification, onboarding en quatre étapes, dashboard "Mes cours", écran de paramètres, écran d'import PDF, écran de suivi de génération en temps réel, lecteur de BD, écran de quiz avec demande de feedback.
8. Design system appliqué intégralement (couleurs, typographie, composants shadcn personnalisés).
9. Tour guidé interactif à la première connexion et tooltips sur les champs clés de l'interface.
10. Documentation API au format OpenAPI/Swagger pour les endpoints principaux.
11. Fichier `README.md` à la racine du projet : stack technique, instructions d'installation, liste des variables d'environnement nécessaires, commandes utiles.
12. Fichier `.env.example` pour le frontend et le backend, sans aucune clé réelle.

Construis la V1 en gardant à l'esprit qu'elle doit rester stable et démontrable avant tout ajout de fonctionnalité supplémentaire. Le socle utilisateur (onboarding, profil, personnalisation) fait partie intégrante de cette V1, au même titre que le pipeline technique : SIA doit se présenter comme une expérience d'apprentissage accueillante, pas seulement comme un outil de conversion.
