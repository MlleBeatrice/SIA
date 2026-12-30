# STORY INTELLIGENCE ACADEMY

## Document maître du projet

**Transform your knowledge into stories.**

| | |
|---|---|
| **Version** | 1.0 |
| **Date** | 19 août 2026 |
| **Statut** | Pré-MVP — phase de conception, développement non commencé |
| **Auteure** | Fondatrice de SIA (développeuse solo, débutante) |
| **Usage prévu** | Document de référence pour le développement avec Kiro |

> **Note méthodologique.** Ce document sépare systématiquement quatre types de contenu :
> - 🟢 **DÉCISION DÉJÀ PRISE** — validée par la fondatrice, ne doit plus être remise en question sans raison majeure.
> - 🔵 **RECOMMANDATION** — proposition de l'auteur de ce document, à valider.
> - 🟠 **QUESTION À DÉCIDER** — point ouvert nécessitant un choix de la fondatrice.
> - ⚪ **FONCTIONNALITÉ FUTURE** — hors périmètre du MVP, mentionnée pour la cohérence de la vision.

---

## Table des matières

1. Identité du projet
2. Problème à résoudre
3. Vision à long terme
4. Utilisateurs cibles
5. Fonctionnement du MVP (parcours en 13 étapes)
6. Principe pédagogique central
7. Système de définitions
8. Système de formules
9. Structure pédagogique interne (modèle de cours)
10. Les six personnages
11. Styles visuels et propriété intellectuelle
12. Storytelling pédagogique
13. Storyboard
14. Génération d'images — comparatif
15. Pipeline de génération d'images
16. Cohérence des personnages
17. Composition des pages
18. Architecture technique
19. Stratégie mobile
20. Architecture IA multi-fournisseurs
21. OpenAI / ChatGPT — clarifications
22. Rhodium AI — vérification
23. Méthode de travail avec Kiro
24. Structure du projet
25. Modèle de données
26. Pipeline complet du PDF
27. Système de validation anti-hallucination
28. Contrôle qualité
29. Sécurité et confidentialité
30. Propriété intellectuelle
31. Coûts (3 niveaux)
32. Stratégie anti-gaspillage
33. Roadmap de développement (14 phases)
34. Plan pour développeuse seule
35. Compétences à apprendre
36. Premier prototype
37. Évolution future (V2 à V6)
38. Architecture future de la plateforme
39. API et contrats
40. Observabilité
41. Système de jobs asynchrones
42. UX/UI et identité visuelle
43. Écrans du MVP
44. Configuration du manga
45. Méthode de travail détaillée avec Kiro
46. Documentation `.kiro/`
47. Stratégie de prompt engineering
48. Sorties structurées (JSON Schema)
49. Stratégie de test
50. Risques du projet
51. Faisabilité (évaluation honnête)
52. Recommandation finale
53. Sources et vérifications
54. Annexe — Les 10 premières tâches

---

# 1. Identité du projet

| Élément | Valeur |
|---|---|
| Nom | Story Intelligence Academy |
| Abréviation | SIA |
| Signature | "Transform your knowledge into stories." |
| Catégorie | EdTech — plateforme IA de transformation de contenu pédagogique en expériences narratives multimédias |
| MVP | PDF → manga éducatif |

🟢 **DÉCISION DÉJÀ PRISE** : le nom, la signature et l'axe MVP (PDF → manga) sont figés pour la phase 1.

Le logo fourni utilise un dégradé bleu-violet, des étoiles, une typographie technologique mais chaleureuse. Cette identité visuelle est traitée en détail à la section 42.

---

# 2. Problème à résoudre

Les cours scolaires et universitaires souffrent de plusieurs limites structurelles quand ils sont présentés uniquement sous forme de texte dense :

- **Charge cognitive élevée** : un cours de physique avec 15 formules et 20 définitions sur 10 pages demande un effort de décodage avant même de commencer à comprendre.
- **Absence de contexte narratif** : un concept sans histoire, sans "pourquoi", est plus difficile à mémoriser (effet bien documenté en pédagogie : la mémorisation narrative surpasse la mémorisation de listes isolées).
- **Intimidation** : les élèves en difficulté associent souvent la longueur du texte à la difficulté du sujet, ce qui crée un blocage avant même la lecture.
- **Uniformité du format** : tous les cours, quel que soit le sujet, prennent la même forme austère, ce qui n'aide pas la différenciation pédagogique.

SIA ne cherche **pas** à raccourcir un cours (un résumé) ni à le rendre "fun" au détriment du contenu. L'objectif est de **restructurer l'information dans un format narratif et visuel qui active davantage de canaux de mémorisation**, tout en garantissant que chaque information pédagogique importante du cours source reste présente et exacte.

**Hiérarchie de priorités non négociable** :

```
Exactitude pédagogique > Compréhension > Mémorisation > Créativité
```

Cette hiérarchie doit être un principe directeur cité dans le fichier `.kiro/steering/pedagogy.md` (voir section 46) : en cas de conflit entre "rendre la scène plus intéressante" et "rester fidèle au cours", l'exactitude gagne toujours.

---

# 3. Vision à long terme

### Court terme (MVP — objet de ce document)
PDF → manga éducatif, un style, six personnages, export image/PDF.

### Moyen terme (V2-V3)
Plusieurs styles visuels, personnalisation par niveau, quiz de validation, narration audio, voix de personnages.

### Long terme (V4-V6)
Vidéo animée, apprentissage adaptatif (détection des lacunes, révision ciblée), comptes enseignants et établissements.

```mermaid
flowchart TD
    A[Cours PDF] --> B[Compréhension par IA]
    B --> C[Expérience narrative structurée]
    C --> D[Manga - MVP]
    D --> E[Audio - V3]
    E --> F[Vidéo - V4]
    F --> G[Quiz / Évaluation - V2]
    G --> H[Identification des lacunes - V5]
    H --> I[Révision personnalisée - V5]
```

🔵 **RECOMMANDATION** : chaque brique (audio, vidéo, quiz) doit être conçue comme un module indépendant qui consomme la même **représentation pédagogique structurée** (section 9), pas comme une fonctionnalité qui repart du PDF brut. C'est ce qui rend la vision long terme réalisable sans tout reconstruire à chaque étape — le cœur du système n'est pas "le manga", c'est "le cours structuré et validé".

---

# 4. Utilisateurs cibles

| Profil | Rôle dans le projet |
|---|---|
| **Utilisateur principal du MVP** | Lycéens et étudiants (15-22 ans) qui révisent un cours PDF déjà reçu (le plus autonome, le plus digital-native, le plus tolérant à un produit encore imparfait) |
| **Utilisateur secondaire** | Collégiens (11-14 ans), avec supervision parentale possible |
| **Utilisateurs futurs** | Enseignants (créer du contenu pour leur classe), parents (suivi), établissements (comptes groupés), enfants du primaire (nécessite une UX et une pédagogie spécifiques, hors MVP) |

**Pourquoi ce choix** : les lycéens/étudiants ont (1) des cours déjà structurés en PDF, (2) l'autonomie pour tester un outil en version bêta, (3) une tolérance plus élevée aux imperfections initiales, (4) un besoin de révision clair et mesurable (examens). Les enfants du primaire demandent une charte de sécurité, une UX simplifiée et une validation parentale — complexité à ne pas porter dès le MVP.

---

# 5. Fonctionnement du MVP — parcours en 13 étapes

| # | Étape | Entrée | Traitement | Sortie | Techno possible | Risque principal |
|---|---|---|---|---|---|---|
| 1 | Arrivée sur SIA | — | Landing page | Utilisateur informé | Next.js | — |
| 2 | Import du PDF | Fichier PDF | Upload, validation taille/format | Fichier stocké | Stockage objet (S3-compatible) | Fichiers corrompus/scannés |
| 3 | Analyse du document | PDF | Détection texte natif vs scanné | Type de PDF identifié | pdfplumber / PyMuPDF | PDF image sans OCR |
| 4 | Extraction du contenu | PDF | Extraction texte + mise en page | Texte brut structuré | PyMuPDF, pdfplumber, Tesseract si scan | Perte de mise en forme (tableaux, colonnes) |
| 5 | Identification pédagogique | Texte brut | LLM avec sortie structurée | JSON (définitions, formules, concepts) | LLM + JSON Schema | Hallucination, omission |
| 6 | Structuration du cours | JSON brut | Organisation en chapitres/sections | Objet `Course` structuré | Backend Python | Structure incohérente |
| 7 | Création du scénario | `Course` structuré | LLM narratif contraint par le contenu source | Script narratif | LLM (prompt "Story Writer") | Dérive créative au détriment du contenu |
| 8 | Sélection des personnages | Script + matière | Règles + LLM | Liste de personnages assignés à la scène | Logique métier + LLM léger | Incohérence de rôle |
| 9 | Construction du storyboard | Script | Découpage en pages/cases | JSON storyboard | LLM (prompt "Storyboard Generator") | Rythme narratif pauvre |
| 10 | Génération des illustrations | Storyboard + fiches personnages | Appels API image | Images de cases | API image (voir section 14) | Incohérence visuelle, coût |
| 11 | Composition des pages | Images + texte + bulles | Assemblage logiciel | Page manga complète | Pillow / Konva.js | Mauvais placement du texte |
| 12 | Lecture | Manga composé | Affichage | Expérience de lecture | Frontend web | Performance sur mobile |
| 13 | Export | Manga | Génération PDF/images | Fichier téléchargeable | ReportLab / pdf-lib | Poids du fichier |

**Validation à chaque étape** : chaque étape doit produire un objet vérifiable (log + statut) avant de déclencher la suivante — voir section 41 (système de jobs).

---

# 6. Principe pédagogique central

L'IA doit identifier, dans le cours source, chacune des catégories suivantes, et **ne jamais les traiter comme du texte accessoire** :

Définitions · Concepts · Explications · Formules · Variables · Unités · Exemples · Calculs · Étapes de raisonnement · Dates · Événements · Listes importantes · Classifications · Relations entre concepts · Exceptions · Règles · Points à mémoriser.

🔵 **RECOMMANDATION** : cette extraction doit produire un objet JSON typé (voir section 9) **avant** toute étape créative. Le scénariste IA (étape 7) ne doit jamais recevoir le PDF brut — il ne doit recevoir que cette extraction validée. Cela empêche mécaniquement la créativité de "manger" le contenu pédagogique, puisque le contenu pédagogique devient une contrainte d'entrée obligatoire du prompt, pas une simple inspiration.

---

# 7. Système de définitions

### Règles de résumé intelligent

1. Ne jamais changer le sens scientifique/technique.
2. Ne jamais inventer un fait non présent dans le cours.
3. Supprimer uniquement les répétitions et le remplissage stylistique.
4. Conserver tous les termes techniques indispensables (ne pas "vulgariser" au point de perdre l'exactitude).
5. Formulation courte, claire, mémorisable (cible : 1 à 2 phrases).

### Structure de données proposée

```json
{
  "id": "def_001",
  "term": "Vitesse",
  "original_text": "texte source intégral tel qu'extrait du PDF",
  "simplified_text": "définition courte reformulée",
  "chapter_id": "chap_02",
  "source_page": 14,
  "confidence_score": 0.94,
  "validated_by_human": false,
  "related_formula_ids": ["formula_003"]
}
```

Le champ `original_text` est **obligatoire** : il permet la validation anti-hallucination (section 27) en comparant à tout moment la version simplifiée à la source.

---

# 8. Système de formules

**Règle absolue** : une formule n'est jamais reformulée librement par une IA "créative". Elle est extraite comme donnée structurée, séparée du texte narratif, et seule la **mise en scène** autour d'elle relève de la création.

```json
{
  "id": "formula_003",
  "latex": "F = m \\times a",
  "variables": [
    {"symbol": "F", "meaning": "Force", "unit": "N"},
    {"symbol": "m", "meaning": "Masse", "unit": "kg"},
    {"symbol": "a", "meaning": "Accélération", "unit": "m/s²"}
  ],
  "conditions": "Valide en mécanique classique (2e loi de Newton)",
  "example_application": "texte de l'exemple source",
  "source_page": 22,
  "validated_by_human": false
}
```

### Séparation contenu fiable / présentation artistique

```mermaid
flowchart LR
    A[Formule extraite - donnée structurée immuable] --> B[Storyboard: référence à formula_id]
    B --> C[Prompt image: ne génère jamais le texte mathématique dans l'image]
    C --> D[Composition de page: la formule est superposée en texte natif/LaTeX rendu, pas en image]
```

🔵 **RECOMMANDATION technique** : ne jamais demander à un modèle de génération d'image de "dessiner" une formule — les modèles d'image sont peu fiables pour du texte précis, surtout mathématique. La formule doit être rendue en HTML/CSS ou LaTeX (bibliothèque **KaTeX**, gratuite et légère) puis superposée sur l'illustration lors de la composition de page. Pour les tableaux, utiliser un rendu HTML natif plutôt qu'une image générée.

Bibliothèques pour l'affichage mathématique : **KaTeX** (rendu rapide, léger, recommandé) ou **MathJax** (plus complet mais plus lourd). Pour les symboles/unités scientifiques : normalisation via une table de correspondance interne (pas besoin d'une librairie tierce pour le MVP).

---

# 9. Structure pédagogique interne (modèle de cours)

```
Course
├── metadata (titre, matière, niveau, langue, date d'import)
├── chapters[]
│   ├── sections[]
│   │   ├── definitions[]
│   │   ├── concepts[]
│   │   ├── formulas[]
│   │   ├── examples[]
│   │   ├── important_points[]
│   │   └── relationships[]   (liens entre concepts, ex: "dépend de", "s'oppose à")
├── exercises[]              (optionnel au MVP)
└── validation_status        (pending / validated / flagged)
```

Cette structure est **la représentation pivot** : le PDF y entre, tout le reste du système (scénario, storyboard, futurs quiz/audio/vidéo) en sort. C'est l'élément le plus important de toute l'architecture — c'est lui qui rend l'évolution vers V2-V6 possible sans réécriture complète.

---

# 10. Les six personnages

🔵 **RECOMMANDATION** — archétypes proposés, améliorés par rapport à la liste initiale pour couvrir davantage de rôles pédagogiques et de matières :

| Personnage | Rôle narratif | Rôle pédagogique | Matières fortes |
|---|---|---|---|
| **Kaï** — l'Aventurier | Héros, moteur de l'action | Pose les questions que se pose l'élève, avance par essais-erreurs | Sciences appliquées, histoire |
| **Lyra** — la Stratège | Analyse, planifie | Structure les raisonnements, relie les concepts entre eux | Mathématiques, logique |
| **Rook** — le Rival | Challenge, doute | Introduit les erreurs fréquentes et les fausses idées à corriger | Toutes matières (rôle "contre-exemple") |
| **Miko** — la Comique | Détend, réagit | Reformule simplement, pose les questions "bêtes" utiles | Langues, matières abstraites |
| **Professeur Elden** — le Mentor | Guide, cadre | Porte les définitions et les formules officielles | Toutes matières (rôle "source de vérité") |
| **Nova** — l'Exploratrice | Découvre, expérimente | Illustre par l'exemple concret, relie théorie et réel | Sciences naturelles, géographie |

Chaque personnage doit avoir une fiche complète : nom, âge approximatif, personnalité, apparence (silhouette, palette de 3-4 couleurs fixes, coiffure, tenue signature), manière de parler, forces/faiblesses, matières privilégiées.

⚪ **FONCTIONNALITÉ FUTURE** : personnalisation de l'avatar personnage par l'utilisateur (V2+).

### Cohérence visuelle entre scènes

Techniques classées par difficulté/coût croissants (voir aussi section 16) :
1. **Character sheet textuelle détaillée** réutilisée dans chaque prompt (le plus simple, gratuit).
2. **Image de référence** fournie en entrée à un modèle supportant l'image-to-image ou les références (ex. Gemini/Nano Banana, GPT-Image).
3. **Seed fixe** quand le modèle le permet.
4. **LoRA** entraîné sur le personnage (nécessite plus de ressources, à réserver à V2+).

🔵 **RECOMMANDATION** : commencer strictement par les techniques 1 et 2. Ne pas envisager de fine-tuning/LoRA avant d'avoir un MVP qui fonctionne — c'est une optimisation, pas un prérequis.

---

# 11. Styles visuels et propriété intellectuelle

Styles originaux proposés (inspirés de **genres**, jamais de franchises) : shōnen d'aventure, fantasy épique, science-fiction, arts martiaux, school manga, mystère, héroïque, comédie.

🟢 **Principe non négociable** : SIA s'inspire de **codes narratifs et visuels de genre** (composition de case, dynamique de mouvement, expressions typées) — jamais de personnages, logos, ou univers protégés (pas de Naruto, One Piece, Dragon Ball, etc., ni dans les prompts ni dans les références visuelles).

🟠 **QUESTION À DÉCIDER** : les styles/genres eux-mêmes (ex. "school manga") ne sont pas protégeables par le droit d'auteur — mais certains noms de studios ou de polices spécifiques peuvent l'être. Un point à faire valider par un professionnel du droit avant la mise en production commerciale (voir section 30).

Pour le MVP : **un seul style visuel** (recommandation : shōnen d'aventure, le plus universel) afin de limiter la complexité de prompt engineering et de coût.

---

# 12. Storytelling pédagogique

Le scénario transforme `Course` structuré → script narratif qui doit :
- Introduire les concepts progressivement (du plus simple au plus complexe).
- Intégrer chaque définition et formule extraites, sans en omettre une seule marquée "importante".
- Utiliser les exemples du cours source comme situations narratives.
- Garder l'humour et l'action comme **vecteurs**, jamais comme substituts du contenu.

**Exemple conceptuel (physique — la 2e loi de Newton)** :

> Kaï pousse un chariot trop lourd et n'arrive pas à le faire avancer. Lyra intervient : *"Ce n'est pas une question de force brute — F = m × a. Plus la masse est grande, plus il te faut de force pour la même accélération."* Rook, sceptique, tente de pousser plus fort sans résultat — jusqu'à ce que Nova propose de réduire la masse en vidant le chariot. Le concept est démontré par l'action, la formule reste affichée en encadré, la définition de "force" et d'"accélération" apparaît dans un encart "à retenir" en bas de page.

Ce schéma — **situation → confusion → intervention du Mentor/Stratège avec la donnée exacte → démonstration par l'action → encart de synthèse** — est le patron narratif de base à répliquer sur chaque concept.

---

# 13. Storyboard

Structure JSON par page :

```json
{
  "page_number": 4,
  "pedagogical_objective": "Illustrer F = m × a",
  "panels": [
    {
      "panel_number": 1,
      "characters": ["kai", "rook"],
      "setting": "cour d'entraînement",
      "action": "Kaï pousse un chariot lourd sans succès",
      "dialogue": [{"character": "kai", "line": "Il ne bouge pas !"}],
      "narration": null,
      "emotion": "frustration",
      "formula_ref": null,
      "definition_ref": null,
      "important_note": null
    },
    {
      "panel_number": 2,
      "characters": ["lyra"],
      "setting": "cour d'entraînement",
      "action": "Lyra explique en pointant le chariot",
      "dialogue": [{"character": "lyra", "line": "F = m × a. La masse compte autant que la force."}],
      "emotion": "confiance",
      "formula_ref": "formula_003",
      "definition_ref": null,
      "important_note": "Encart formule affiché en bas de case"
    }
  ]
}
```

---

# 14. Génération d'images — comparatif

⚠️ Les modèles et prix évoluent rapidement (vérification faite le 19/08/2026 sur des sources agrégées de février 2026 — à revérifier avant tout engagement financier). Ordres de grandeur, pas des prix contractuels.

| Solution | Qualité | Coût indicatif / image | Cohérence personnages | Références image | API | Démarrage gratuit |
|---|---|---|---|---|---|---|
| **Google Gemini 2.5 Flash Image ("Nano Banana")** | Bonne | ~0,039 $ payant ; **quota gratuit quotidien généreux** (jusqu'à ~500 requêtes/jour rapporté début 2026) | Bonne avec image de référence | Oui (image-to-image) | Oui, simple | ✅ Oui |
| **Google Imagen 4 Fast** | Très bonne | ~0,02 $/image | Moyenne (pas de référence forte) | Limité | Oui | Via crédits d'essai |
| **Gemini 3 Pro Image ("Nano Banana Pro")** | Excellente, rendu texte précis | ~0,134 $ (1-2K) à 0,24 $ (4K) | Très bonne (cohérence multi-sujets) | Oui | Oui, **pas de palier gratuit API** | Non (hors crédits new-user ~300 $) |
| **OpenAI GPT-Image-1 / GPT-Image-1.5** | Très bonne | de ~0,009 $ (mini, qualité basse) à ~0,17 $ (haute qualité) selon modèle/résolution | Bonne avec prompt détaillé | Limité nativement | Oui | Non (payant dès le départ, hors crédits promo) |
| **Stable Diffusion / Flux (local, open source)** | Variable, bonne avec un bon modèle (ex. Flux.1-dev) | **0 $** en génération locale (coût = électricité/matériel) | Bonne via ControlNet/LoRA, mais demande plus de travail technique | Oui (ControlNet, IP-Adapter) | Auto-hébergé (ComfyUI) | ✅ Gratuit si GPU local ou service gratuit (ex. quotas Hugging Face) |

🔵 **RECOMMANDATION pour le MVP (Niveau 1 — prototype quasi gratuit)** : commencer par **Gemini 2.5 Flash Image**, pour son quota gratuit quotidien et sa capacité d'image-to-image utile à la cohérence des personnages. Prévoir **Imagen 4 Fast** ou **Nano Banana Pro** comme option de montée en qualité une fois le produit validé et monétisé. Ne pas exclure une piste **Stable Diffusion/Flux en local** si la fondatrice dispose d'un GPU correct (16 Go+ de VRAM) — coût nul, mais courbe d'apprentissage plus raide (à réserver à la phase "compétences niveau 8", section 35).

Ce choix doit être revalidé par des tests réels avant tout engagement — les prix et quotas de ce secteur changent en quelques semaines.

---

# 15. Pipeline de génération d'images

```mermaid
flowchart TD
    A[Storyboard - JSON case] --> B[Character references - fiches personnages]
    B --> C[Scene prompt - texte structuré]
    C --> D[Image generation - API]
    D --> E[Quality check - automatique + visuel]
    E -->|échec| D
    E -->|succès| F[Upscaling si nécessaire]
    F --> G[Composition de page]
```

**Pourquoi ne pas générer directement une page complète avec texte** : les modèles d'image actuels restent peu fiables pour du texte long, précis et bien positionné (bulles, formules). Générer **des illustrations séparées, sans texte**, puis composer la page en logiciel (bulles, texte, formules en couche superposée) donne un contrôle total sur la lisibilité, permet de corriger le texte sans regénérer l'image (donc économise des coûts), et garantit l'exactitude des formules (section 8).

---

# 16. Cohérence des personnages — classement par difficulté

| Technique | Difficulté | Coût | Recommandé pour |
|---|---|---|---|
| Character sheet textuelle détaillée dans chaque prompt | Très facile | Gratuit | MVP — à faire dès le départ |
| Prompts structurés (template fixe par personnage) | Facile | Gratuit | MVP |
| Image-to-image avec référence | Facile-moyen | Faible | MVP dès que l'API le permet |
| Seed fixe | Facile | Gratuit | Complément, si disponible |
| Embeddings/IP-Adapter | Moyen | Faible-moyen | V2 |
| LoRA personnage | Difficile | Moyen (entraînement) | V2-V3, si qualité insuffisante |
| Fine-tuning complet | Difficile | Élevé | Non recommandé avant la traction produit |

---

# 17. Composition des pages

Éléments à gérer : cases, bulles de dialogue, narration, titres, encarts "définition", encarts "formule", encarts "à retenir", numérotation de page, transitions visuelles.

🔵 **RECOMMANDATION technique** : composition côté serveur avec **Pillow (Python)** pour l'assemblage image + texte, ou **Konva.js / Fabric.js** côté frontend si un éditeur interactif est souhaité plus tard (V2, personnalisation manuelle du manga par l'utilisateur). Pour le MVP, une composition automatisée côté backend (Pillow) est suffisante et plus simple à maintenir seule.

---

# 18. Architecture technique

### Comparatif frontend

| Option | Avantage | Inconvénient | Adapté débutante ? |
|---|---|---|---|
| **Next.js (React)** | Écosystème énorme, déploiement simple (Vercel gratuit), SSR facile | Courbe d'apprentissage React | ✅ Oui — le plus documenté pour apprendre avec l'aide d'un agent IA |
| Nuxt (Vue) | Syntaxe plus simple à apprendre | Écosystème plus petit, moins de contenus tutoriels avec agents IA | Oui, alternative correcte |

🔵 **RECOMMANDATION** : **Next.js**, pour la richesse de la documentation et le fait que les agents de codage (dont Kiro) sont particulièrement bien entraînés dessus.

### Comparatif backend

| Option | Avantage | Inconvénient |
|---|---|---|
| **Python / FastAPI** | Écosystème IA/PDF/image en Python (PyMuPDF, Pillow, transformers…), typage propre, async natif | — |
| Node.js | Un seul langage front/back | Écosystème traitement PDF/image moins mature |

🔵 **RECOMMANDATION** : **Python/FastAPI**, car tout le pipeline de traitement (PDF, IA, images) est nativement plus riche en Python — cela évite d'écrire deux fois la logique ou de multiplier les langages appris.

### Stack complète recommandée

| Brique | Choix recommandé | Justification |
|---|---|---|
| Frontend | Next.js + Tailwind CSS | Écosystème, déploiement gratuit (Vercel) |
| Backend | Python + FastAPI | Écosystème IA/PDF riche |
| Base de données | PostgreSQL (via Supabase en MVP) | Relationnel, gratuit en MVP, migrable |
| Stockage fichiers | Supabase Storage (MVP) → S3-compatible (Cloudflare R2) en croissance | Gratuit au départ, pas de coût de sortie (egress) chez Cloudflare R2 |
| File d'attente / jobs | Celery + Redis (ou solution managée légère comme Upstash Redis gratuit) | Génération asynchrone obligatoire (section 41) |
| Cache | Redis (même instance que la queue au MVP) | Mutualisation des coûts |
| Authentification | Supabase Auth | Gratuit jusqu'à 50 000 utilisateurs actifs mensuels, intégré à la DB |
| Monitoring/Logging | Logs structurés + Sentry (plan gratuit) | Suffisant au MVP |
| Déploiement | Vercel (frontend) + Railway ou Render (backend) | Coût quasi nul en MVP, scalable ensuite |
| CI/CD | GitHub Actions (gratuit pour dépôts publics/privés dans une limite généreuse) | Standard, bien supporté par Kiro |

🟠 **QUESTION À DÉCIDER** : héberger le backend sur Railway ou Render — les deux ont des offres gratuites/à très bas coût comparables (quelques dollars/mois pour un usage MVP). À tester au moment de la phase 2 (section 33).

---

# 19. Stratégie mobile

| Option | MVP ? | Commentaire |
|---|---|---|
| Responsive web (Next.js mobile-first) | ✅ Oui | Un seul code, déploiement immédiat, pas d'app store |
| PWA (Progressive Web App) | 🔵 Recommandé en V1.5 | Ajout léger sur la base Next.js existante : icône installable, fonctionnement hors-ligne partiel |
| React Native / Flutter | ⚪ Futur | Nécessaire seulement si des fonctionnalités natives (notifications push avancées, lecture hors-ligne complète) deviennent indispensables |
| App native | ⚪ Futur lointain | Non justifié avant une base d'utilisateurs significative |

🔵 **RECOMMANDATION** : **web responsive mobile-first dès le MVP**, puis **PWA** en amélioration rapide et peu coûteuse. Ne pas construire d'application native avant d'avoir validé le produit — c'est le piège classique de sur-ingénierie pour une développeuse seule.

---

# 20. Architecture IA multi-fournisseurs

```
AIProvider (interface abstraite)
├── OpenAIProvider
├── GoogleProvider (Gemini)
├── AnthropicProvider (Claude)
├── LocalProvider (modèle open source auto-hébergé, futur)
└── ...
```

🔵 **RECOMMANDATION** : définir une interface Python unique, par exemple :

```python
class AIProvider(ABC):
    def generate_text(self, prompt: str, schema: dict | None = None) -> dict: ...
    def generate_image(self, prompt: str, reference_images: list[str] | None = None) -> bytes: ...
```

Chaque fournisseur implémente cette interface. Le reste de l'application (extraction pédagogique, scénario, storyboard) appelle uniquement `AIProvider`, jamais directement le SDK d'un fournisseur. Changer de fournisseur = changer une ligne de configuration, pas réécrire le code métier. C'est le principe d'inversion de dépendance appliqué à l'IA — un point que Kiro doit respecter strictement dès la phase 1 du backend.

---

# 21. OpenAI / ChatGPT — clarifications

- **ChatGPT** est l'application grand public (interface de chat), avec ses propres abonnements (gratuit/Plus/etc.).
- **L'API OpenAI** est un service séparé, facturé à l'usage (au token pour le texte, à l'image pour la génération visuelle), utilisée pour intégrer un modèle dans une application tierce comme SIA.
- **Le modèle utilisé via API** n'est pas "ChatGPT" au sens produit : c'est le modèle sous-jacent (ex. GPT-4o, GPT-4o mini) accessible via des appels programmatiques, indépendamment de l'interface ChatGPT.

### Facturation (vérifié le 19/08/2026, données de sources agrégées datées de février 2026 — les prix officiels évoluent, à revérifier sur platform.openai.com avant intégration)
- Modèles "mini" (ex. GPT-4o mini) : de l'ordre de 0,15 $ par million de tokens en entrée et 0,60 $ en sortie — nettement moins cher que les modèles "complets".
- Génération d'image (GPT-Image) : de l'ordre de quelques centimes à ~0,17 $ par image selon la qualité et la résolution demandées.
- **Rien n'est gratuit par défaut sur l'API** (contrairement à certains free tiers Google) — un crédit d'essai est parfois offert à la création de compte, montant et durée variables.

### Limiter les coûts et éviter qu'un utilisateur consomme trop
- Fixer un **quota de générations par utilisateur/jour** (ex. 1 manga complet gratuit par semaine en phase bêta).
- Utiliser un modèle "mini"/économique pour les étapes d'extraction texte (moins critique en qualité) et réserver le modèle le plus coûteux à la génération d'image finale.
- Mettre en cache les résultats intermédiaires (ne jamais régénérer un scénario déjà validé).
- Génération basse résolution pour les brouillons, haute résolution uniquement après validation utilisateur (section 32).

---

# 22. Rhodium AI — vérification

🟠 **QUESTION À DÉCIDER — information non vérifiable.**

Plusieurs recherches web ciblées (requêtes "Rhodium AI API Africa", "Rhodium AI platform API", "Rhodium AI low cost AI access African developers") n'ont fait remonter **aucune source fiable, officielle ou documentée** correspondant à un service nommé "Rhodium AI" offrant un accès low-cost à plusieurs IA pour l'Afrique. Les résultats obtenus concernent d'autres entités sans rapport (CDIAL AI, Rheobot, Rhesis AI, etc.) et ne permettent pas de confirmer :
- l'existence réelle du service sous ce nom exact ;
- s'il propose une API ;
- quelles IA il donnerait accès ;
- son modèle de tarification ;
- ses conditions d'utilisation.

**Recommandation** : ne pas intégrer Rhodium AI à l'architecture tant que son existence et ses conditions n'ont pas été vérifiées directement (site officiel, documentation technique, retours d'utilisateurs identifiables). Si la fondatrice dispose d'un lien ou d'une source précise, il faudra la fournir pour une vérification ciblée. En attendant, l'architecture multi-fournisseurs (section 20) permet d'ajouter Rhodium AI plus tard sans refonte, s'il s'avère réel et pertinent — **c'est justement l'intérêt de ne jamais coder en dur un seul fournisseur**.

---

# 23-24-45-46. Méthode de travail avec Kiro et structure `.kiro/`

*(Sections regroupées car étroitement liées — voir aussi 45/46 plus bas pour le détail du workflow)*

Kiro (AWS) est un IDE agentique basé sur VS Code, fonctionnant sur Amazon Bedrock, avec deux modes : **Vibe** (prompt libre, l'agent modifie directement le code) et **Spec** (l'agent produit `requirements.md`, `design.md`, `tasks.md` avant d'implémenter). Il utilise nativement des **steering files** (contexte persistant du projet) et des **hooks** (automatisations sur événements). *(Vérifié le 19/08/2026 via la documentation AWS et plusieurs retours d'utilisateurs — Kiro était en preview gratuite avec un plan payant annoncé ; à reconfirmer sur kiro.dev avant de planifier un budget.)*

🔵 **RECOMMANDATION** : utiliser systématiquement le **mode Spec** pour toute fonctionnalité non triviale, jamais le mode Vibe pour du code de production. Le mode Vibe est acceptable uniquement pour des scripts jetables ou des expérimentations.

### Structure `.kiro/` recommandée

```
.kiro/
├── steering/
│   ├── product.md          # vision, MVP, ce qu'on NE construit PAS maintenant
│   ├── architecture.md     # stack, structure de dossiers, conventions API
│   ├── coding-standards.md # style Python/TS, nommage, tests obligatoires
│   ├── ai-rules.md         # règle de séparation contenu fiable / créatif (sections 6-8)
│   └── pedagogy.md         # hiérarchie exactitude > compréhension > mémorisation > créativité
│
└── specs/
    ├── pdf-ingestion/
    ├── course-analysis/
    ├── story-generation/
    ├── characters/
    ├── storyboard/
    └── manga-generation/
```

### Workflow concret

1. Documentation à jour dans `.kiro/steering/`.
2. Kiro lit la documentation avant toute tâche.
3. Kiro produit une spec (`requirements.md`, `design.md`, `tasks.md`) pour la fonctionnalité demandée.
4. Validation humaine de la spec **avant** tout code généré.
5. Kiro implémente **une tâche à la fois**, jamais toute la spec d'un coup.
6. Tests automatiques sur la tâche.
7. Validation humaine du résultat.
8. Tâche suivante.

🟢 **Principe non négociable** : ne jamais demander "construis toute l'application" en un seul prompt. Chaque mission donnée à Kiro doit correspondre à **une tâche de la roadmap (section 33)**, avec un critère de réussite explicite.

---

# 25. Structure du projet (arborescence)

```
sia/
├── frontend/                  # Next.js
│   ├── app/
│   ├── components/
│   └── lib/
├── backend/                   # FastAPI
│   ├── app/
│   │   ├── api/                # routes (endpoints REST)
│   │   ├── core/                # config, sécurité
│   │   ├── models/              # modèles DB (SQLAlchemy)
│   │   ├── schemas/             # schémas Pydantic (validation entrée/sortie)
│   │   ├── services/
│   │   │   ├── pdf_extraction/
│   │   │   ├── pedagogical_analysis/
│   │   │   ├── story_generation/
│   │   │   ├── storyboard/
│   │   │   ├── image_generation/
│   │   │   └── page_composition/
│   │   ├── ai_providers/        # abstraction multi-fournisseurs (section 20)
│   │   └── jobs/                # tâches asynchrones (Celery)
│   └── tests/
├── .kiro/
├── docs/
└── README.md
```

---

# 26. Modèle de données (entités principales)

| Entité | Nécessaire au MVP ? |
|---|---|
| User | ✅ |
| Document (PDF uploadé) | ✅ |
| Course | ✅ |
| Chapter, Definition, Concept, Formula, Example | ✅ |
| Character | ✅ (les 6 personnages, données fixes au MVP) |
| Story, Scene, Panel | ✅ |
| Image | ✅ |
| Manga | ✅ |
| GenerationJob | ✅ (essentiel — section 41) |
| Quiz | ⚪ V2 |

🔵 **RECOMMANDATION** : schéma relationnel PostgreSQL classique, une table par entité listée, clés étrangères explicites (`chapter.course_id`, `panel.page_id`, etc.), et un champ `validation_status` sur `Course`, `Definition` et `Formula` pour le système de validation (section 27).

---

# 27. Pipeline complet du PDF

```mermaid
flowchart TD
    A[PDF] --> B[Détection du type: texte natif / scanné / mixte]
    B -->|texte natif| C[Extraction texte + mise en page]
    B -->|scanné| D[OCR - Tesseract]
    D --> C
    C --> E[Segmentation en chapitres/sections]
    E --> F[Analyse pédagogique - LLM + JSON Schema]
    F --> G[Structuration en objet Course]
    G --> H[Validation anti-hallucination]
    H --> I[Scénarisation]
```

Cas particuliers à gérer : PDF avec tableaux (extraction dédiée, ex. `camelot` ou `pdfplumber.extract_tables`), PDF avec formules en image (nécessite OCR spécialisé ou signalement manuel si non fiable), PDF avec mise en page en colonnes multiples (attention à l'ordre de lecture lors de l'extraction).

---

# 28. Système de validation anti-hallucination

**Principe** : séparation stricte entre **contenu source fiable** (extrait tel quel du PDF, jamais modifié par la couche créative) et **contenu créatif** (scénario, dialogues, mise en scène).

Vérifications automatiques proposées :
- Chaque `Formula.latex` généré doit être comparé caractère par caractère à une extraction indépendante du texte source (double extraction croisée).
- Chaque `Definition.simplified_text` doit passer un contrôle de similarité sémantique avec `original_text` (embedding + score de similarité minimal) pour détecter une dérive de sens.
- Comptage : le nombre de concepts/définitions/formules extraits doit être comparé à une estimation indépendante (ex. comptage d'occurrences de mots-clés type "définition", "formule", symboles mathématiques) pour détecter des omissions.
- Toute anomalie place l'objet en `validation_status = "flagged"` pour revue humaine avant de continuer le pipeline.

---

# 29. Contrôle qualité

| Dimension | Critères | Mesure |
|---|---|---|
| **Pédagogique** | Fidélité, couverture des concepts, exactitude, clarté | Taux de concepts source retrouvés dans le manga ; score de similarité définitions |
| **Artistique** | Cohérence des personnages, qualité des décors, lisibilité | Contrôle visuel manuel (MVP) + comparaison d'embeddings d'image (V2) |
| **Technique** | Temps de génération, coût, taux d'erreur, disponibilité | Logs + dashboard (section 40) |

🔵 **RECOMMANDATION MVP** : tests automatiques pour la dimension pédagogique (mesurable), contrôle manuel pour la dimension artistique (pas de budget pour un système automatique de contrôle visuel au démarrage).

---

# 30. Sécurité et confidentialité

- **Fichiers utilisateurs** : stockage chiffré au repos (géré nativement par Supabase Storage/S3), accès restreint par règles de sécurité au niveau ligne (Row Level Security PostgreSQL).
- **Données personnelles** : minimiser la collecte (email, nom, rien de plus au MVP), politique de confidentialité claire dès le lancement public.
- **Authentification** : gérée par Supabase Auth (JWT), pas de mot de passe géré en interne.
- **Clés API/secrets** : jamais dans le code, variables d'environnement + gestionnaire de secrets du fournisseur d'hébergement.
- **Suppression des fichiers** : politique de rétention claire (ex. suppression du PDF source après 30 jours si l'utilisateur ne le réclame pas), droit à l'effacement sur demande.
- **Protection contre les abus** : quotas par utilisateur, limitation de débit (rate limiting) sur les endpoints de génération.

⚪ Les utilisateurs mineurs impliquent des obligations légales spécifiques (consentement parental selon les juridictions) — à traiter avant toute ouverture à un public de collégiens/enfants (au-delà du MVP lycéens/étudiants).

---

# 31. Propriété intellectuelle

- **PDF importés** : appartiennent à l'utilisateur ou à l'établissement d'origine — SIA ne doit revendiquer aucun droit sur le contenu source, uniquement sur la transformation produite (à préciser dans les CGU).
- **Images générées** : les conditions de propriété dépendent du fournisseur d'IA utilisé (certains cèdent les droits d'usage commercial, d'autres non) — **point à vérifier précisément dans les CGU de chaque fournisseur avant monétisation**.
- **Personnages et styles** : originaux par construction (section 11), stratégie "inspiration par genre, jamais par franchise".

🟠 **QUESTION À DÉCIDER, nécessite un avis juridique professionnel** : droits exacts sur les images générées par IA selon le fournisseur choisi, et statut légal du contenu généré par IA dans la juridiction de la fondatrice — ce point dépasse le cadre de ce document technique.

---

# 32. Coûts — 3 niveaux

⚠️ Prix indicatifs, vérifiés en février 2026 via sources agrégées, à reconfirmer sur les pages officielles avant tout engagement. Fortement dépendants du volume réel.

### Niveau 1 — Prototype quasi gratuit (développement solo, quelques tests)

| Poste | Solution | Coût |
|---|---|---|
| IA texte | Gemini API free tier (jusqu'à ~1000 req/jour selon modèle) | 0 $ |
| IA image | Gemini 2.5 Flash Image free tier | 0 $ |
| Base de données | Supabase free tier (500 Mo) | 0 $ |
| Stockage | Supabase Storage free tier | 0 $ |
| Hébergement backend | Railway/Render (paliers gratuits ou ~1-5 $/mois) | 0-5 $/mois |
| Hébergement frontend | Vercel free tier | 0 $ |
| Domaine | Nom de domaine (.com ou équivalent) | ~10-15 $/an |
| **Total mensuel estimé** | | **~0-10 $/mois** |

### Niveau 2 — MVP public (petite base d'utilisateurs, dizaines à centaines)

| Poste | Solution | Coût indicatif |
|---|---|---|
| IA texte | Gemini payant (Flash-Lite ~0,10 $/0,40 $ par million de tokens) ou mix free/payant | Quelques $ à quelques dizaines $/mois |
| IA image | Imagen 4 Fast (~0,02 $/image) ou Nano Banana (~0,039 $/image) | Dépend du volume — ex. 1000 images/mois ≈ 20-40 $ |
| Base de données | Supabase Pro (25 $/mois) si dépassement du free tier | ~25 $/mois |
| Hébergement | Railway/Render payant léger | ~10-20 $/mois |
| **Total mensuel estimé** | | **~80-150 $/mois** (fortement variable selon usage réel) |

### Niveau 3 — Production (centaines à milliers d'utilisateurs)

Coûts dominés par la génération d'images (poste le plus variable), nécessitant :
- Négociation de tarifs volume avec le(s) fournisseur(s) IA.
- Cache agressif et réutilisation de générations (section 33).
- Possible bascule vers un modèle open source auto-hébergé (Flux/Stable Diffusion sur GPU loué) si le volume le justifie économiquement.
- Budget à établir précisément une fois des données réelles d'usage disponibles — **aucune estimation chiffrée fiable ne peut être donnée sans ces données**.

---

# 33. Stratégie anti-gaspillage

- Modèles locaux/gratuits pour les étapes non critiques (extraction, brouillon de scénario).
- Cache systématique : ne jamais régénérer un scénario ou une image déjà validés par l'utilisateur.
- Génération basse résolution/qualité pour les brouillons, haute qualité uniquement après validation explicite.
- Limitation du nombre de tentatives de régénération par case (ex. 2 maximum avant intervention manuelle).
- File d'attente avec priorité (les utilisateurs payants passent avant les gratuits, si un modèle freemium est adopté plus tard).
- Quotas quotidiens par compte.
- Compression d'image adaptée au support (mobile vs export PDF haute résolution).

---

# 34. Roadmap de développement — 14 phases

| Phase | Objectif | Sortie attendue | Critère de passage à la suivante |
|---|---|---|---|
| **0** | Documentation | `.kiro/steering/` complet | Steering files validés par la fondatrice |
| **1** | Environnement | Dépôt Git, Next.js + FastAPI démarrent en local | `npm run dev` et `uvicorn` fonctionnent |
| **2** | Interface de base | Landing page + auth | Connexion/inscription fonctionnelle |
| **3** | Upload PDF | Endpoint d'upload + stockage | Un PDF est stocké et récupérable |
| **4** | Extraction | Texte brut extrait d'un PDF texte natif | Texte extrait correspond visuellement au PDF |
| **5** | Analyse pédagogique | JSON structuré (définitions, formules, concepts) | Sortie JSON valide selon le schéma, testée sur 3 PDF différents |
| **6** | Scénario | Script narratif généré à partir du JSON validé | Scénario intègre 100% des formules/définitions marquées importantes |
| **7** | Personnages | 6 fiches personnages figées + logique de sélection | Sélection cohérente testée sur 3 scénarios |
| **8** | Storyboard | JSON storyboard généré | Storyboard cohérent avec le scénario, validé manuellement |
| **9** | Génération d'image | Pipeline complet (section 15) opérationnel | Une case illustrée correctement générée de bout en bout |
| **10** | Composition manga | Pages assemblées (image + bulles + texte + formules) | Une page complète lisible générée automatiquement |
| **11** | Export | PDF/images téléchargeables | Export fonctionnel sur mobile et desktop |
| **12** | Tests | Suite de tests (section 48) | Couverture des chemins critiques |
| **13** | MVP public | Déploiement, quotas, monitoring actifs | Premier utilisateur externe complète le parcours sans bug bloquant |

🔵 **RECOMMANDATION** : ne jamais passer à la phase suivante sans avoir un critère de réussite explicite validé — c'est la meilleure protection contre la dérive typique "trop de code généré, rien de testé".

---

# 35. Plan pour développeuse seule — ce qu'il faut éviter

À ne **pas** faire au MVP : microservices, Kubernetes, dizaines de services séparés, architecture événementielle complexe, multi-cloud, technologies non maîtrisées "parce que c'est à la mode".

🔵 **Principe directeur** : **simple → propre → évolutive**. Un monolithe FastAPI bien structuré en modules (`services/`) est largement suffisant pour des milliers d'utilisateurs — la séparation en microservices n'apporte de valeur qu'à partir d'une échelle et d'une équipe que le projet n'a pas encore.

---

# 36. Compétences à apprendre — progression

| Niveau | Sujet | Objectif |
|---|---|---|
| 1 | Fondamentaux (variables, fonctions, contrôle de flux, Git) | Comprendre le code généré par Kiro, pas seulement l'accepter |
| 2 | Frontend (React/Next.js, composants, state) | Modifier l'UI sans dépendre entièrement de l'agent |
| 3 | Backend (FastAPI, routes, requêtes/réponses) | Comprendre le flux de données |
| 4 | Base de données (SQL de base, relations) | Lire et adapter le schéma |
| 5 | API (REST, JSON, authentification) | Concevoir de nouveaux endpoints |
| 6 | IA (prompting, sorties structurées) | Écrire/ajuster les prompts du pipeline |
| 7 | Traitement PDF (extraction, OCR) | Déboguer les cas limites |
| 8 | Génération d'images (prompt engineering visuel) | Améliorer la cohérence des personnages |
| 9 | Déploiement (CI/CD, environnements) | Autonomie pour mettre en production |

🟢 **Principe** : apprentissage **en construisant**, pas en amont — chaque phase de la roadmap (section 34) est l'occasion d'apprendre le niveau correspondant, pas un prérequis bloquant.

---

# 37. Premier prototype

**Cible exacte** : un PDF de cours de 5 à 10 pages (idéalement science ou histoire, avec au moins une formule ou une définition claire) → extraction → analyse pédagogique → scénario → **3 à 5 pages de manga**, un seul style visuel, personnages fixes, pas d'export soigné (juste des images téléchargeables une à une).

- **Technologies** : FastAPI + PostgreSQL local (ou Supabase) + Gemini API (texte et image, free tier).
- **Données** : 2-3 PDF de test choisis par la fondatrice elle-même, couvrant des matières différentes.
- **Tests** : vérification manuelle que chaque définition/formule du PDF source apparaît bien dans le manga généré.
- **Résultat attendu** : un manga imparfait visuellement, mais **pédagogiquement fidèle à 100%** — la priorité du prototype est de valider le pipeline de fidélité, pas la qualité artistique.

---

# 38. Évolution future (V2 à V6)

| Version | Ajouts |
|---|---|
| V2 | Plusieurs styles visuels, personnalisation (niveau, longueur, ton), quiz de validation |
| V3 | Audio, narration, voix des personnages (synthèse vocale) |
| V4 | Vidéo animée à partir des pages/scènes |
| V5 | Apprentissage adaptatif (détection des lacunes, révision ciblée) |
| V6 | Comptes enseignants, classes, partage, établissements |

---

# 39. Architecture future de la plateforme

```mermaid
flowchart TD
    A[Frontend] --> B[API Gateway]
    B --> C[Backend]
    C --> D[AI Orchestrator]
    D --> E[Document Processing]
    D --> F[Pedagogical Engine]
    D --> G[Story Engine]
    D --> H[Image Engine]
    D --> I[Audio Engine - V3]
    D --> J[Video Engine - V4]
    C --> K[Storage]
    C --> L[Database]
    C --> M[Analytics]
```

🔵 **Ce qui est nécessaire maintenant** : Frontend, Backend (monolithe modulaire faisant office d'"orchestrateur" simplifié), Document Processing, Pedagogical Engine, Story Engine, Image Engine, Storage, Database.
⚪ **Réservé au futur** : API Gateway séparée, Audio/Video Engine en modules indépendants, Analytics avancée — l'architecture en modules internes du MVP (section 25) permet cette séparation plus tard sans réécriture complète.

---

# 40. API et contrats (exemples)

| Endpoint | Rôle |
|---|---|
| `POST /courses` | Créer un cours (upload PDF associé) |
| `POST /courses/{id}/analyze` | Déclencher l'analyse pédagogique (asynchrone) |
| `GET /courses/{id}` | Récupérer le cours structuré et son statut |
| `POST /stories` | Générer un scénario à partir d'un cours validé |
| `POST /mangas` | Lancer la génération complète du manga |
| `GET /mangas/{id}` | Récupérer le manga (statut ou résultat) |
| `GET /jobs/{id}` | Suivre l'avancement d'une tâche asynchrone |

Volontairement limité — pas de multiplication d'endpoints avant qu'un besoin réel ne l'impose.

---

# 41. Observabilité

Suivre : erreurs (par étape du pipeline), temps de génération par étape, coût par génération (texte/image), taux d'échec et de régénération, générations rejetées par le contrôle qualité.

🔵 **RECOMMANDATION MVP** : Sentry (plan gratuit) pour les erreurs, logs structurés (JSON) stockés et consultables, un tableau de bord simple (même une table PostgreSQL interrogée manuellement au départ) pour le coût cumulé par jour — pas besoin d'un outil d'observabilité complexe avant la phase 13.

---

# 42. Système de jobs asynchrones

```mermaid
sequenceDiagram
    Utilisateur->>Backend: Crée un projet manga
    Backend->>Queue: Enfile le Job
    Queue->>Worker: Analyse pédagogique
    Worker->>Queue: Scénario
    Queue->>Worker: Génération images
    Worker->>Queue: Composition
    Queue->>Worker: Export
    Worker->>Backend: Notification (statut = terminé)
    Backend->>Utilisateur: Notification / mise à jour UI
```

🔵 **RECOMMANDATION** : **Celery + Redis** pour la gestion des tâches longues, avec un objet `GenerationJob` en base qui trace le statut à chaque étape (`pending`, `analyzing`, `generating_story`, `generating_images`, `composing`, `done`, `failed`), interrogé par le frontend via polling simple au MVP (le websocket temps réel est une optimisation future, pas un prérequis).

---

# 43. UX/UI et identité visuelle

Le logo SIA (bleu-violet en dégradé, étoiles, typographie technologique) suggère une direction artistique **"technologie créative"** : sérieux et fiable (bleu, structure) tout en restant ludique et inspirant (violet, étoiles, dégradé).

🔵 **RECOMMANDATION de direction artistique** :
- Palette principale : dégradé bleu profond → violet, avec un accent doré/blanc pour les éléments "à retenir" (contraste fort, lisibilité).
- Typographie : une police géométrique moderne pour les titres, une police lisible et neutre pour le corps de texte (pas de police "manga japonaise" clichée, qui casserait l'identité originale de SIA).
- Ton visuel : rassurant pour les parents (interface épurée, pas surchargée), stimulant pour les jeunes (accents ludiques, étoiles, micro-animations).
- Mobile-first strict : la lecture du manga doit être pensée d'abord pour un écran de téléphone (défilement vertical fluide), le format desktop est une adaptation, pas l'inverse.

---

# 44. Écrans du MVP

| # | Écran | Objectif |
|---|---|---|
| 1 | Landing page | Présenter la proposition de valeur, inciter à l'inscription |
| 2 | Inscription/connexion | Créer un compte, se connecter |
| 3 | Dashboard | Voir ses cours et mangas en cours/terminés |
| 4 | Upload du cours | Déposer un PDF |
| 5 | Configuration du manga | Choisir les options (section 45) |
| 6 | Progression de génération | Suivre l'avancement (statut du job) |
| 7 | Aperçu du storyboard | Valider/ajuster avant génération complète (optionnel MVP) |
| 8 | Lecture du manga | Défilement, zoom, navigation entre pages |
| 9 | Export | Télécharger en PDF/images |
| 10 | Historique | Retrouver les mangas précédemment générés |

---

# 45. Configuration du manga — ce qui doit réellement être au MVP

| Option | Au MVP ? | Justification |
|---|---|---|
| Style visuel | ❌ Non (un seul style fixe) | Limiter la complexité de prompt engineering initiale |
| Niveau (collège/lycée/université) | ✅ Oui | Impacte directement le vocabulaire du scénario, faible coût d'implémentation |
| Longueur (rapide/standard/approfondi) | ✅ Oui | Impacte le nombre de pages, facile à paramétrer |
| Ton (sérieux/aventure/humoristique/épique) | ❌ Non (ton fixe "aventure") | Complexité de prompt supplémentaire à réserver à V2 |

---

# 46. Stratégie de prompt engineering

```
PDF ANALYZER → PEDAGOGICAL EXTRACTOR → DEFINITION SUMMARIZER → FORMULA EXTRACTOR
→ STORY WRITER → CHARACTER SELECTOR → STORYBOARD GENERATOR → IMAGE PROMPT GENERATOR
→ QUALITY CONTROLLER
```

Chaque maillon a un rôle unique et une sortie strictement typée (JSON Schema), consommée par le maillon suivant. Ne jamais fusionner ces rôles dans un seul prompt géant : cela rend le système impossible à déboguer (une hallucination sur une formule serait indissociable d'une erreur de mise en scène) et impossible à faire évoluer indépendamment (changer le style narratif ne doit jamais risquer de casser l'extraction pédagogique).

---

# 47. Sorties structurées (JSON Schema)

🔵 **RECOMMANDATION forte** : utiliser systématiquement les **structured outputs** (JSON Schema imposé au modèle) plutôt que du texte libre à parser. Avantages : validation automatique (Pydantic côté backend), retries ciblés en cas d'échec de schéma, fallback possible vers un modèle plus simple si le premier échoue. Un texte libre parsé "à la main" est une source d'erreurs silencieuses difficile à détecter — un JSON Schema violé est une erreur explicite et immédiatement détectable.

---

# 48. Stratégie de test

| Type | Objet |
|---|---|
| Tests unitaires | Fonctions d'extraction, de validation, de composition |
| Tests d'intégration | Pipeline complet sur un PDF de référence |
| Tests IA | Vérification de la fidélité pédagogique sur un petit dataset de cours de référence (5-10 PDF variés, couvrant plusieurs matières) |
| Tests visuels | Contrôle manuel de cohérence des personnages sur un échantillon |
| Tests pédagogiques | Taux de couverture des concepts marqués "importants" |
| Tests de régression | Rejouer le dataset de référence à chaque évolution majeure du pipeline |

🔵 **RECOMMANDATION** : constituer ce petit dataset de cours de référence dès la phase 5 de la roadmap — c'est l'outil le plus précieux pour mesurer objectivement si une modification du pipeline **améliore ou dégrade** la fidélité pédagogique.

---

# 49. Risques du projet

| Risque | Probabilité | Impact | Solution |
|---|---|---|---|
| Coût des générations qui explose | Moyenne | Élevé | Quotas, cache, modèles économiques par défaut (section 32-33) |
| Hallucinations / erreurs scientifiques | Élevée sans garde-fou | Très élevé | Système de validation anti-hallucination (section 28) |
| Formules incorrectes | Moyenne | Très élevé | Séparation stricte contenu fiable/créatif (section 8) |
| Incohérence des personnages | Élevée sans technique dédiée | Moyen | Character sheets + image-to-image (section 16) |
| Génération lente | Moyenne | Moyen | File d'attente asynchrone, feedback de progression |
| Droits d'auteur (styles/IP) | Faible si respect strict des règles | Élevé si non respecté | Styles originaux, jamais de franchise (section 11) |
| Dépendance à un fournisseur IA | Moyenne | Moyen | Architecture multi-fournisseurs (section 20) |
| Sécurité des données | Faible avec bonnes pratiques | Élevé | Section 30 |
| Difficulté technique pour une débutante seule | Élevée | Élevé | Roadmap en petites étapes, apprentissage progressif (sections 34-36) |
| Abandon par surcharge | Élevée pour un projet de cette ampleur | Critique | **Priorité absolue au scope réduit du MVP**, ne jamais élargir avant validation |

---

# 50. Faisabilité — évaluation honnête

| Dimension | Note /10 | Explication |
|---|---|---|
| **Faisabilité technique** | 7/10 | Chaque brique individuelle (extraction PDF, LLM structuré, génération d'image, composition) est une technologie mature et bien documentée. La difficulté vient de l'orchestration fiable de l'ensemble, pas d'un verrou technologique bloquant. |
| **Faisabilité pour une développeuse seule** | 5/10 | Réaliste **si et seulement si** le scope est strictement limité au MVP décrit (section 5, 37) et si la progression suit la roadmap en petites étapes. Le document complet de 57 sections, pris dans son intégralité comme cible immédiate, n'est **pas** réaliste pour une personne seule et débutante — c'est une vision de plateforme complète, pas un plan de sprint. |
| **Faisabilité financière** | 8/10 | Le niveau 1 (section 32) permet un développement quasi gratuit. Le vrai risque financier apparaît au niveau 3, dépendant du succès du produit — un "bon problème à avoir". |
| **Complexité du MVP tel que redéfini ici** | 6/10 | Reste ambitieux (pipeline IA en plusieurs étapes + génération d'image + composition), mais découpable en tâches gérables une par une. |
| **Complexité du produit complet (vision 57 sections)** | 9/10 | Très élevée. C'est un produit de plateforme EdTech multimédia complète — comparable en ampleur à des produits construits par des équipes de plusieurs personnes sur plusieurs années. |

**À dire clairement, sans chercher à plaire** : l'ambition du document source (54 sections couvrant vision, IA, architecture, mobile, audio, vidéo, apprentissage adaptatif, comptes établissements...) dépasse largement ce qu'une personne seule et débutante peut construire dans un délai raisonnable si elle tente de tout avancer en parallèle. La bonne nouvelle : **le MVP réel (PDF → manga fidèle, un style, six personnages) est, lui, atteignable**, à condition de résister à la tentation d'ajouter des fonctionnalités de la vision long terme avant que ce cœur ne soit solide et testé sur de vrais utilisateurs.

---

# 51. Recommandation finale

## La stack recommandée

**Frontend** : Next.js + Tailwind CSS, déployé sur Vercel.
**Backend** : Python + FastAPI, déployé sur Railway ou Render.
**Base de données** : PostgreSQL via Supabase.
**Stockage** : Supabase Storage (migration vers Cloudflare R2 si croissance).
**Jobs asynchrones** : Celery + Redis.
**IA texte/image** : Gemini API (free tier au démarrage), via une couche d'abstraction `AIProvider` permettant d'ajouter OpenAI/Anthropic/autres sans réécriture.
**Auth** : Supabase Auth.
**Dev tool** : Kiro, en mode Spec, une tâche à la fois.

## Alternatives possibles
- Backend Node.js si une préférence personnelle forte existe (non recommandé ici pour les raisons données en section 18).
- Nuxt à la place de Next.js si Vue est déjà plus familier.
- Génération d'image locale (Flux/Stable Diffusion) si un GPU est disponible, en complément du Gemini API.

## Le MVP exact
Un PDF de cours → extraction fiable → analyse pédagogique validée → scénario fidèle → 6 personnages fixes → storyboard → images générées et cohérentes → page composée avec bulles/formules/définitions → lecture → export basique. **Un seul style visuel.** Pas de personnalisation avancée. Pas de quiz, pas d'audio, pas de vidéo.

## Ce qu'il ne faut PAS construire maintenant
Multi-styles visuels, audio/vidéo, apprentissage adaptatif, comptes enseignants/établissements, personnalisation fine (ton, longueur avancée), microservices, application mobile native, système de paiement (tant qu'il n'y a pas d'utilisateurs), LoRA/fine-tuning de personnages, API Gateway séparée.

## Les 10 premières tâches

1. Rédiger les fichiers `.kiro/steering/` (product, architecture, coding-standards, ai-rules, pedagogy) — phase 0.
2. Initialiser le dépôt Git, la structure de dossiers (section 25), Next.js et FastAPI qui démarrent en local — phase 1.
3. Configurer Supabase (base de données + auth + stockage) et connecter le backend — phase 1.
4. Construire la landing page et le flux inscription/connexion — phase 2.
5. Construire l'endpoint d'upload PDF + stockage + page d'upload frontend — phase 3.
6. Implémenter l'extraction de texte pour un PDF texte natif (sans OCR dans un premier temps) — phase 4.
7. Définir le JSON Schema de `Course` structuré (définitions, formules, concepts) et implémenter le premier prompt "Pedagogical Extractor" avec sortie structurée — phase 5.
8. Tester cette extraction sur 3 PDF de matières différentes et ajuster le prompt jusqu'à une fidélité satisfaisante (constituer ici le premier petit dataset de test, section 48) — phase 5.
9. Créer les fiches des 6 personnages (données fixes en base) et implémenter le prompt "Story Writer" consommant uniquement le `Course` structuré validé — phase 6-7.
10. Générer un premier scénario complet sur un PDF de test et le faire relire manuellement pour vérifier que 100% des formules/définitions marquées importantes y apparaissent — critère de sortie du premier prototype réel (section 37).

---

# 52. Sources et vérifications

Recherches effectuées le 19 août 2026 :

- **Rhodium AI** : aucune source fiable trouvée confirmant l'existence d'un service sous ce nom offrant un accès low-cost multi-IA pour l'Afrique — voir section 22, point non résolu.
- **Kiro** : documentation officielle AWS (aws.amazon.com/documentation-overview/kiro) et retours d'utilisateurs (dev.to, alternativeto.net) — IDE agentique basé sur Amazon Bedrock, modes Vibe/Spec, steering files, hooks, MCP. Preview initialement gratuite avec plan payant annoncé (~19 $/mois évoqué lors du lancement mi-2025) — **à reconfirmer sur kiro.dev avant tout engagement**, les conditions ayant pu évoluer.
- **Prix OpenAI API** (GPT-4o mini, GPT-Image) : sources agrégées datées de fin 2024 à février 2026 — ordres de grandeur seulement, à revérifier sur platform.openai.com/pricing.
- **Prix Gemini API** (texte et image, free tier) : sources agrégées datées de février 2026, mentionnant une réduction des quotas gratuits en décembre 2025 — à revérifier sur ai.google.dev/pricing, ce secteur changeant rapidement.
- **Supabase / Railway / hébergement** : comparatifs communautaires (dev.to, g2.com) datés de 2025 — structure générale fiable, montants exacts à reconfirmer sur les pages officielles.

⚠️ **Rappel important** : ce secteur (modèles IA, prix, quotas) évolue en semaines, pas en mois. Aucun chiffre de ce document ne doit être considéré comme contractuel — une vérification sur les pages officielles est nécessaire avant tout engagement financier ou technique.
