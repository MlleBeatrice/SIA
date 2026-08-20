# Story Intelligence Academy (SIA) — Requirements

## 1. Identité du Projet

| Champ | Valeur |
|-------|--------|
| Nom | Story Intelligence Academy |
| Abréviation | SIA |
| Signature | "Transform your knowledge into stories." |
| Type | Plateforme EdTech — IA générative appliquée à la pédagogie |
| Fondatrice | Développeuse solo, débutante, code de A à Z avec assistance IA |
| Contrainte budget | Minimiser les dépenses au maximum |

---

## 2. Vision

SIA transforme des cours et contenus pédagogiques en expériences d'apprentissage narratives et multimédias grâce à l'intelligence artificielle.

**Première forme de contenu ciblée :** PDF → Manga éducatif

Le manga conserve les informations pédagogiques du cours tout en les transformant en une expérience narrative, visuelle et mémorable.

### Hiérarchie des priorités (invariable)

```
1. EXACTITUDE PÉDAGOGIQUE (jamais sacrifiée)
2. COMPRÉHENSION
3. MÉMORISATION
4. IMMERSION
5. CRÉATIVITÉ
```

> L'aspect narratif/manga ne doit JAMAIS conduire à supprimer ou déformer les connaissances importantes.

---

## 3. Principes Fondamentaux

### 3.1 Le JSON n'est PAS le produit final

- La sortie visible par l'utilisateur est un **manga complet** (pages illustrées avec texte intégré).
- Le JSON est une **représentation interne** utilisée entre les moteurs du système.
- L'utilisateur ne voit normalement jamais le JSON.
- Rôle du JSON : structurer les connaissances, assurer la traçabilité, permettre la régénération, contrôler l'exactitude.

### 3.2 Textes intégrés directement dans la bande dessinée

Le produit final n'est PAS image + texte séparé. Le texte n'est JAMAIS livré comme un document séparé.

Les pages finales contiennent physiquement et directement :
- Dialogues et bulles
- Textes narratifs
- Définitions
- Formules mathématiques
- Encadrés pédagogiques
- Titres et annotations

Le résultat doit pouvoir être :
- Lu directement dans SIA
- Exporté en PDF
- Exporté en images

### 3.3 Le modèle d'image ne génère PAS le texte

L'IA de génération d'image produit les **illustrations** (personnages, décors, expressions).
Un **moteur de composition** (Manga Composer) superpose ensuite le texte structuré sur les illustrations.

Avantages :
- Exactitude du texte garantie
- Correction sans régénération de l'illustration
- Traduction future possible
- Contrôle précis des formules mathématiques
- Repositionnement des bulles
- Changement de taille du texte

### 3.4 Formules = éléments critiques

- Extraites, structurées, validées, conservées intégralement
- Rendues avec une technologie fiable (LaTeX/KaTeX/MathJax ou équivalent)
- Jamais traitées comme du texte créatif
- Conservation : formule, variables, signification, unités, conditions, exemples

**Provenance des formules :**
Pour chaque formule importante, le système doit conserver autant que possible :
- Page source dans le PDF
- Position / bounding box si disponible
- Représentation textuelle
- Représentation LaTeX
- Variables et unités
- Conditions d'utilisation
- Signification

La formule originale doit pouvoir être retrouvée dans le document source.

### 3.5 Définitions = éléments critiques

- Jamais supprimées pour rendre le manga plus amusant
- Condensation autorisée si : sens conservé, termes techniques préservés, pas d'invention
- Distinction obligatoire : DÉFINITION SOURCE vs DÉFINITION SIMPLIFIÉE
- Possibilité de vérifier la correspondance entre les deux versions

### 3.6 Traçabilité des connaissances

Principe architectural : pouvoir suivre le parcours de chaque information importante.

```
Élément du PDF (page, position)
  → Élément pédagogique structuré (knowledge element)
    → Scène du scénario
      → Case du storyboard
        → Page finale du manga
```

### 3.7 Couverture pédagogique

Chaque élément pédagogique critique doit apparaître dans le résultat final, mais peut être présenté sous différentes formes :
- Dialogue
- Narration
- Formule affichée
- Encadré pédagogique
- Annotation
- Élément visuel

> Il n'est PAS imposé que chaque élément soit obligatoirement prononcé dans un dialogue.

Le système doit maintenir une **matrice de couverture** :
```
knowledge_element → scene → panel → final_page
```

### 3.8 Le Knowledge Engine est le cœur

Le manga n'est qu'une **représentation** des connaissances. Le cœur du système est la couche qui transforme un cours en représentation structurée. Les différents formats de sortie (manga, audio, quiz, vidéo) sont des consommateurs de cette couche.

### 3.9 Character System

Le projet prévoit **six personnages originaux** ayant :
- Des caractéristiques physiques distinctes
- Des personnalités différentes
- Des rôles narratifs complémentaires
- Des fonctions pédagogiques spécifiques

Exigences :
- Les personnages doivent être **originaux** et ne pas reproduire directement des personnages protégés de mangas existants
- Leur cohérence visuelle et narrative doit être maintenue entre les cases et les pages
- Le système doit disposer d'une **Character Bible** définissant chaque personnage
- Une structure de données doit permettre au système de référencer les personnages de manière cohérente

### 3.10 Educational Profile

Le modèle pédagogique doit pouvoir accueillir :
- Niveau scolaire
- Tranche d'âge
- Langue
- Difficulté
- Objectif pédagogique

> Cette fonctionnalité n'est pas entièrement implémentée dans le P0, mais l'architecture doit pouvoir l'accueillir.

### 3.11 AI Provider Abstraction

- SIA ne doit PAS être verrouillée sur un fournisseur IA unique
- Les fournisseurs LLM et Image doivent être interchangeables via une abstraction
- Les clés API doivent rester dans les variables d'environnement
- Aucune dépendance directe codée en dur vers un fournisseur spécifique

### 3.12 Architecture simple

Pour le P0, NE PAS introduire :
- Microservices
- Kubernetes
- Redis
- Celery
- Infrastructure distribuée

Sans justification explicite et validée.

---

## 4. Niveaux du Projet

### Règle absolue : ne JAMAIS mélanger les niveaux

---

## 5. Requirements P0 — Proof of Concept

**Objectif :** Prouver techniquement que le pipeline complet fonctionne de bout en bout.

**Entrée :** Un petit PDF pédagogique (quelques pages)
**Sortie :** Quelques pages de manga éducatif avec texte physiquement intégré

### 5.1 Exigences fonctionnelles P0

| ID | Requirement | Priorité |
|----|-------------|----------|
| P0-F01 | Charger un fichier PDF local | Must |
| P0-F02 | Extraire le texte et la structure du PDF | Must |
| P0-F03 | Identifier les éléments pédagogiques : concepts, définitions, formules, exemples | Must |
| P0-F04 | Structurer les connaissances en représentation interne (JSON) | Must |
| P0-F05 | Conserver les formules exactement telles qu'elles apparaissent dans le source | Must |
| P0-F06 | Conserver la provenance des formules (page, position si disponible, LaTeX) | Must |
| P0-F07 | Distinguer définition source et définition simplifiée | Must |
| P0-F08 | Générer un scénario narratif à partir des connaissances structurées | Must |
| P0-F09 | Utiliser les six personnages définis dans la Character Bible | Must |
| P0-F10 | Générer un storyboard avec layouts variables selon le rythme narratif | Must |
| P0-F11 | Générer des illustrations cohérentes avec la Character Bible | Must |
| P0-F12 | Composer les pages finales : illustrations + texte intégré (bulles, définitions, formules) | Must |
| P0-F13 | Rendre les formules avec une technologie fiable (pas de dessin IA) | Must |
| P0-F14 | Exporter le résultat en PDF ou images consultables | Should |
| P0-F15 | Maintenir la traçabilité entre éléments du PDF et éléments du manga | Should |
| P0-F16 | Maintenir la matrice de couverture pédagogique | Should |
| P0-F17 | Prévoir la structure pour le profil éducatif (sans implémentation complète) | Should |

### 5.2 Exigences non-fonctionnelles P0

| ID | Requirement |
|----|-------------|
| P0-NF01 | Fonctionne en local (pas de cloud obligatoire) |
| P0-NF02 | Architecture simple — pas de microservices, pas de Kubernetes |
| P0-NF03 | Pas de système de comptes, paiement ou abonnement |
| P0-NF04 | Dépenses minimales (utiliser tiers gratuits ou APIs avec free tier si possible) |
| P0-NF05 | Code maintenable par une développeuse débutante |
| P0-NF06 | Fournisseurs IA interchangeables (abstraction LLM et Image) |
| P0-NF07 | Contrats de données explicites entre chaque moteur |
| P0-NF08 | Clés API dans variables d'environnement uniquement |

### 5.3 Ce qui n'est PAS dans le P0

- Interface web
- Authentification
- Base de données persistante
- File d'attente de jobs (Celery/Redis)
- Multi-utilisateurs
- Personnalisation de style par l'utilisateur
- Audio, vidéo, quiz
- Paiement, abonnement
- Application mobile native
- Dashboard
- Système multi-utilisateurs

---

## 6. Requirements MVP

**Objectif :** Transformer le P0 en une petite application web utilisable par un utilisateur réel.

### 6.1 Exigences fonctionnelles MVP

| ID | Requirement | Priorité |
|----|-------------|----------|
| MVP-F01 | Interface web pour uploader un PDF | Must |
| MVP-F02 | Traitement et génération du manga via le pipeline P0 | Must |
| MVP-F03 | Suivi de progression pendant la génération | Must |
| MVP-F04 | Lecture du manga directement dans l'application | Must |
| MVP-F05 | Export du manga en PDF | Must |
| MVP-F06 | Historique minimal des générations | Should |
| MVP-F07 | Authentification (si réellement nécessaire pour l'historique) | Could |

### 6.2 Exigences non-fonctionnelles MVP

| ID | Requirement |
|----|-------------|
| MVP-NF01 | Application web déployable (hébergement simple) |
| MVP-NF02 | Temps de génération acceptable pour un utilisateur (feedback de progression) |
| MVP-NF03 | Stockage des résultats (base de données + fichiers) |
| MVP-NF04 | Coûts maîtrisés |

---

## 7. Requirements Produit Complet (vision long terme)

> ⚠️ Ces éléments sont des directions futures. Ils ne sont PAS engagés pour le développement actuel.

- Plusieurs styles de sortie (manga, BD héroïque, etc.)
- Personnalisation des personnages et du style narratif
- Audio et narration vocale
- Vidéo
- Quiz et exercices générés
- Apprentissage adaptatif
- Comptes enseignants, classes, établissements
- Analytics d'apprentissage
- Application mobile native
- Multi-langues
- Profil éducatif complet avec adaptation du contenu

---

## 8. Glossaire

| Terme | Définition |
|-------|-----------|
| Knowledge Engine | Moteur central qui transforme un cours en représentation structurée des connaissances |
| Story Engine | Moteur qui transforme les connaissances structurées en scénario narratif |
| Storyboard Engine | Moteur qui transforme le scénario en description case par case avec layouts |
| Image Engine | Moteur qui génère les illustrations à partir des descriptions du storyboard et de la Character Bible |
| Manga Composer | Moteur qui assemble illustrations + texte structuré en pages finales avec système de layout |
| Représentation interne | Structure JSON utilisée entre les moteurs (invisible pour l'utilisateur) |
| Traçabilité | Capacité à suivre le parcours d'une information du PDF source à la page finale |
| Character Bible | Document de référence définissant les personnages (apparence, personnalité, rôle narratif, fonction pédagogique) |
| Matrice de couverture | Vérification que chaque élément pédagogique critique apparaît dans le manga final |
| Educational Profile | Ensemble de paramètres décrivant le contexte pédagogique (niveau, âge, langue, difficulté, objectif) |
| Data Contract | Schéma d'entrée/sortie explicite entre deux moteurs du pipeline |
| LLMProvider | Abstraction permettant d'interchanger les fournisseurs de modèles de langage |
| ImageProvider | Abstraction permettant d'interchanger les fournisseurs de génération d'images |
| Formula Provenance | Ensemble des métadonnées permettant de retrouver une formule dans le document source |
