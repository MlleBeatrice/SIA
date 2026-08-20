# Story Intelligence Academy (SIA)

**"Transform your knowledge into stories."**

## Objectif

SIA est une plateforme EdTech qui utilise l'intelligence artificielle pour transformer des cours et contenus pédagogiques en manga éducatif.

Le manga conserve les informations pédagogiques du cours tout en les transformant en une expérience narrative, visuelle et mémorable.

## Statut actuel : P0 — Proof of Concept

Ce projet est actuellement au stade de prototype (P0). L'objectif est de prouver que le pipeline complet fonctionne de bout en bout, localement.

## Architecture du pipeline

```
PDF
 → PDF Processor (extraction du contenu)
   → Knowledge Engine (structuration pédagogique)
     → Story Engine (scénario narratif)
       → Storyboard Engine (découpage en cases)
         → Image Engine (illustrations)
           → Manga Composer (assemblage final)
             → MANGA FINAL
```

## Fonctionnement

- Le projet fonctionne **localement** (pas de cloud, pas de serveur web).
- Les moteurs sont implémentés **progressivement**.
- Le JSON est une représentation **interne** uniquement (l'utilisateur reçoit un manga).
- Les fournisseurs IA (LLM, images) sont **interchangeables** via abstraction.

## Structure du projet

```
sia/
├── app/              # Code source principal
│   ├── contracts/    # Schémas de données entre moteurs
│   ├── engines/      # Moteurs du pipeline
│   ├── providers/    # Abstraction des fournisseurs IA
│   ├── characters/   # Character Bible (6 personnages)
│   ├── config/       # Configuration
│   └── utils/        # Utilitaires
├── data/             # Données du pipeline
│   ├── input/        # PDFs source
│   ├── intermediate/ # Résultats intermédiaires (JSON interne)
│   └── output/       # Manga final (illustrations, pages, PDF)
├── tests/            # Tests
├── main.py           # Point d'entrée
└── requirements.txt  # Dépendances Python
```

## Installation

```bash
# Créer l'environnement virtuel
python -m venv .venv

# Activer l'environnement (Windows)
.venv\Scripts\activate

# Installer les dépendances (aucune pour l'instant)
pip install -r requirements.txt

# Copier et remplir les variables d'environnement
copy .env.example .env

# Exécuter
python main.py
```

## Prochaines étapes

1. ~~Tâche 0.1 — Initialisation du projet~~ ✅
2. Tâche 0.2 — Data Contracts (schémas d'entrée/sortie)
3. Tâche 0.3 — Character Bible
4. Tâche 0.4 — AI Provider Abstraction
5. Tâche 0.5 — Test Fixture
6. Phase 1 — PDF Processor + Knowledge Engine
7. Phase 2 — Story Engine + Storyboard Engine
8. Phase 3 — Image Engine + Manga Composer
9. Phase 4 — Pipeline complet
