# Story Intelligence Academy (SIA) — Plan d'Implémentation P0

## Objectif du P0

Prouver que le pipeline complet fonctionne de bout en bout :
**PDF → Extraction → Connaissances structurées → Scénario → Storyboard → Illustrations → Composition → Manga final**

Le P0 est un prototype local, sans interface web, sans authentification, sans infrastructure complexe.

---

## Sous-phases du P0

| Sous-phase | Périmètre | Testable indépendamment |
|------------|-----------|------------------------|
| **P0-A** | PDF → Knowledge | Oui : on vérifie que l'extraction et la structuration fonctionnent |
| **P0-B** | Knowledge → Story → Storyboard | Oui : on vérifie le scénario et le découpage en cases |
| **P0-C** | Storyboard → Images → Composition | Oui : on vérifie la génération visuelle et l'assemblage |
| **P0-D** | Pipeline complet → Manga final | Oui : test end-to-end |

---

## Phase 0 : Fondations (avant tout moteur)

### Tâche 0.1 — Initialisation du projet
- [ ] Créer la structure de dossiers du projet Python
- [ ] Initialiser l'environnement (venv ou poetry)
- [ ] Créer un fichier `.env.example` pour les clés API
- [ ] Créer un fichier de configuration (config.py ou settings.py)
- [ ] Mettre en place le `.gitignore`

### Tâche 0.2 — Data Contracts (schémas)
- [ ] Définir le schéma `DocumentStructure` (sortie PDF Processor)
- [ ] Définir le schéma `KnowledgeBase` (sortie Knowledge Engine)
- [ ] Définir le schéma `Scenario` (sortie Story Engine)
- [ ] Définir le schéma `Storyboard` (sortie Storyboard Engine)
- [ ] Définir le schéma `PanelDescription` (entrée Image Engine)
- [ ] Définir le schéma `MangaPages` (sortie Manga Composer)
- [ ] Définir le schéma `FormulaElement` avec provenance complète
- [ ] Définir le schéma `DefinitionElement` (source + simplifiée)
- [ ] Définir le schéma `EducationalProfile` (structure prévisionnelle)
- [ ] Valider que les schémas s'enchaînent sans incohérence

### Tâche 0.3 — Character Bible
- [ ] Définir la structure de données pour un personnage
- [ ] Créer les fiches des 6 personnages originaux (nom, apparence, personnalité, rôle narratif, fonction pédagogique)
- [ ] Stocker la Character Bible en JSON
- [ ] Valider que la structure est utilisable par le Story Engine et l'Image Engine

### Tâche 0.4 — AI Provider Abstraction
- [ ] Définir l'interface abstraite `LLMProvider` (méthodes : generate, structured_generate)
- [ ] Définir l'interface abstraite `ImageProvider` (méthodes : generate_image)
- [ ] Implémenter au moins un provider concret pour chaque (celui choisi pour le P0)
- [ ] Configuration par variables d'environnement

### Tâche 0.5 — Test Fixture
- [ ] Créer un petit PDF de test contrôlé contenant :
  - Plusieurs concepts (minimum 3)
  - Au moins une définition complète
  - Au moins deux formules mathématiques
  - Un exemple
  - Une relation entre concepts
- [ ] Documenter les éléments attendus (liste des knowledge elements que le Knowledge Engine devrait extraire)
- [ ] Ce document servira de référence pour mesurer la couverture

---

## Phase 1 : P0-A — PDF → Knowledge

### Tâche 1.1 — PDF Processor
- [ ] Évaluer les bibliothèques d'extraction PDF (PyPDF2, pdfplumber, PyMuPDF, marker)
- [ ] Implémenter l'extraction du texte brut
- [ ] Extraire la structure (titres, sections, paragraphes)
- [ ] Extraire les formules avec position et page
- [ ] Produire une sortie conforme au schéma `DocumentStructure`
- [ ] Tester avec le PDF fixture et valider la qualité

### Tâche 1.2 — Knowledge Engine
- [ ] Implémenter l'appel LLM (via LLMProvider) pour identifier les éléments pédagogiques
- [ ] Extraire : concepts, définitions (source + simplifiée), formules (avec provenance), exemples, relations
- [ ] Attribuer un identifiant unique à chaque élément (`ke_XXX`)
- [ ] Classifier l'importance (critical, high, medium, low)
- [ ] Conserver la provenance complète des formules
- [ ] Produire une sortie conforme au schéma `KnowledgeBase`
- [ ] Inclure le champ `educational_profile` (optionnel pour P0)

### Tâche 1.3 — Validation P0-A
- [ ] Comparer les éléments extraits avec la liste attendue (fixture)
- [ ] Vérifier que les formules sont conservées intégralement
- [ ] Vérifier que les définitions n'ont pas été inventées
- [ ] Vérifier la provenance (page, position) des formules
- [ ] Produire un rapport de couverture

---

## Phase 2 : P0-B — Knowledge → Story → Storyboard

### Tâche 2.1 — Story Engine
- [ ] Implémenter l'appel LLM pour transformer les connaissances en scénario narratif
- [ ] Intégrer la Character Bible : les personnages utilisés doivent correspondre aux fiches
- [ ] Chaque élément critique/high doit apparaître dans le scénario
- [ ] Formes de présentation variées (dialogue, narration, formule, encadré, annotation, visuel)
- [ ] Maintenir les liens de traçabilité (`knowledge_element.id` → scene)
- [ ] Produire la matrice de couverture
- [ ] Sortie conforme au schéma `Scenario`

### Tâche 2.2 — Storyboard Engine
- [ ] Implémenter le découpage du scénario en pages et cases
- [ ] Layouts variables selon le rythme narratif et la densité pédagogique
- [ ] Pour chaque case : description visuelle + personnages (avec référence Character Bible) + texte à intégrer
- [ ] Maintenir la traçabilité (scene → panel → knowledge_element)
- [ ] Sortie conforme au schéma `Storyboard`

### Tâche 2.3 — Validation P0-B
- [ ] Vérifier que tous les éléments critiques/high sont couverts dans le scénario
- [ ] Vérifier que les formules apparaissent textuellement
- [ ] Vérifier que les personnages sont utilisés de manière cohérente
- [ ] Vérifier la matrice de couverture complète

---

## Phase 3 : P0-C — Storyboard → Images → Composition

### Tâche 3.1 — Image Engine
- [ ] Choisir et configurer un modèle via l'abstraction ImageProvider
- [ ] Construire les prompts à partir des descriptions visuelles + Character Bible
- [ ] Générer les illustrations SANS texte
- [ ] Tester la cohérence de style et de personnages entre cases
- [ ] Stocker les illustrations avec métadonnées

### Tâche 3.2 — Manga Composer : layout de base
- [ ] Choisir la technologie de composition
- [ ] Implémenter le système de layout (pages, panels, positions, dimensions)
- [ ] Implémenter le placement des illustrations dans les panels
- [ ] Implémenter les bulles avec dialogues
- [ ] Implémenter les encadrés de narration

### Tâche 3.3 — Manga Composer : éléments pédagogiques
- [ ] Implémenter le rendu des formules (KaTeX→SVG, matplotlib, ou autre)
- [ ] Implémenter les encadrés de définition
- [ ] Implémenter les annotations et titres
- [ ] Gérer le z-index (superposition correcte)
- [ ] Valider que les formules sont lisibles et exactes

### Tâche 3.4 — Export
- [ ] Générer les pages finales en images (PNG)
- [ ] Assembler les pages en PDF
- [ ] Vérifier que le texte est physiquement intégré (pas séparé)
- [ ] Vérifier la lisibilité globale

---

## Phase 4 : P0-D — Pipeline complet

### Tâche 4.1 — Intégration bout en bout
- [ ] Connecter tous les moteurs en un script d'exécution séquentiel
- [ ] Exécuter le pipeline complet sur le PDF fixture
- [ ] Produire le manga final

### Tâche 4.2 — Vérification qualité
- [ ] Vérifier la traçabilité end-to-end : chaque formule/définition du PDF est-elle dans le manga ?
- [ ] Vérifier la lisibilité des pages
- [ ] Vérifier l'exactitude des formules dans le rendu final
- [ ] Vérifier la cohérence des personnages
- [ ] Vérifier la matrice de couverture finale
- [ ] Identifier les points faibles et limitations

### Tâche 4.3 — Documentation P0
- [ ] Documenter les choix techniques validés
- [ ] Documenter les limitations identifiées
- [ ] Documenter les axes d'amélioration pour le MVP
- [ ] Mettre à jour les specs si nécessaire

---

## Ordre d'exécution

```
Phase 0 (fondations : contracts, characters, abstractions, fixture)
    → Phase 1 / P0-A (PDF → Knowledge)
        → Phase 2 / P0-B (Knowledge → Story → Storyboard)
            → Phase 3 / P0-C (Storyboard → Images → Composition)
                → Phase 4 / P0-D (intégration complète)
```

> La Phase 0 doit être complétée AVANT l'implémentation des moteurs.
> Chaque sous-phase (P0-A, P0-B, P0-C) peut être testée indépendamment.

---

## Critères de succès du P0

| Critère | Validation |
|---------|-----------|
| Le pipeline s'exécute de bout en bout | Un PDF entre → un manga sort |
| Les formules sont exactes dans le manga final | Comparaison avec le PDF source |
| Les définitions sont présentes et correctes | Vérification manuelle |
| Le texte est physiquement intégré dans les pages | Inspection visuelle |
| Les personnages sont cohérents entre les cases | Inspection visuelle |
| La traçabilité fonctionne | On peut retrouver où chaque élément apparaît |
| La matrice de couverture est positive | Aucun élément critique manquant |
| Le résultat est lisible | Une personne peut lire et comprendre le cours |
| Les providers sont interchangeables | Changement de config = changement de provider |

---

## Hors scope P0 (rappel)

- Interface web / UI
- Authentification / comptes
- Base de données persistante
- Déploiement cloud
- Multi-styles
- Audio / vidéo / quiz
- Personnalisation par l'utilisateur
- Performance / optimisation poussée
- Architecture microservices / distribuée
- Paiement / abonnement
- Application mobile
- Dashboard
- Système multi-utilisateurs
