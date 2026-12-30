# SIA — Story Intelligence Academy

**Transform your knowledge into stories.**

SIA est une plateforme SaaS qui transforme des cours en histoires pédagogiques puis en bandes dessinées, avec génération automatique de quiz pour faciliter l'apprentissage.

## 🎯 Vision

SIA accompagne l'étudiant du cours brut jusqu'à la maîtrise complète de la notion, en rendant l'apprentissage visuel, narratif et engageant.

## 📚 Stack Technique

### Frontend
- **Next.js 14** (App Router)
- **React 18** + TypeScript
- **Tailwind CSS** + shadcn/ui
- **Framer Motion** pour les animations

### Backend
- **Laravel 11** (API REST)
- **Laravel Sanctum** (authentification)
- **Laravel Reverb** (temps réel)
- **MySQL** (base de données)
- **Redis** (cache + queues)

### Intelligence Artificielle
- **Groq** (génération de texte : résumé, histoire, quiz)
- **Imole API** (génération d'images de BD)
- Extraction PDF avec bibliothèques PHP natives

### Stockage
- **Cloudflare R2** (fichiers PDF, images générées, BD assemblées)

### Déploiement
- Frontend : **Vercel** (plan gratuit)
- Backend : **Railway** ou VPS économique
- Base de données : Instance MySQL gérée
- Redis : **Upstash** (free tier)

## 🚀 Installation

### Prérequis
- **Node.js 18+** et npm
- **PHP 8.2+** 
- **Composer** (gestionnaire de dépendances PHP) - [installer Composer](https://getcomposer.org/download/)
- **MySQL 8.0+** ou MariaDB
- **Redis** (pour le cache et les queues)

### 1. Cloner le projet
```bash
git clone <repository-url>
cd sia
```

### 2. Installation Backend

```bash
cd backend
composer install
cp .env.example .env
php artisan key:generate
```

Configurer les variables d'environnement dans `backend/.env` :

```env
# Base de données
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=sia
DB_USERNAME=root
DB_PASSWORD=

# Redis
REDIS_HOST=127.0.0.1
REDIS_PASSWORD=null
REDIS_PORT=6379

# Groq API
GROQ_API_KEY=your_groq_api_key_here

# Imole API
IMOLE_API_KEY=your_imole_api_key_here

# Cloudflare R2
R2_ACCOUNT_ID=your_r2_account_id
R2_ACCESS_KEY_ID=your_r2_access_key
R2_SECRET_ACCESS_KEY=your_r2_secret_key
R2_BUCKET=sia-storage
R2_URL=https://your-bucket.r2.cloudflarestorage.com

# Laravel Reverb
REVERB_APP_ID=sia-app
REVERB_APP_KEY=your_reverb_key
REVERB_APP_SECRET=your_reverb_secret
REVERB_HOST=localhost
REVERB_PORT=8080
REVERB_SCHEME=http

# Queue
QUEUE_CONNECTION=redis
```

Exécuter les migrations :

```bash
php artisan migrate
php artisan db:seed
```

### 3. Installation Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
```

Configurer les variables d'environnement dans `frontend/.env.local` :

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_REVERB_HOST=localhost
NEXT_PUBLIC_REVERB_PORT=8080
NEXT_PUBLIC_REVERB_KEY=your_reverb_key
NEXT_PUBLIC_REVERB_SCHEME=http
```

### 4. Démarrer les services

**Terminal 1 - Backend API :**
```bash
cd backend
php artisan serve
```

**Terminal 2 - Laravel Reverb :**
```bash
cd backend
php artisan reverb:start
```

**Terminal 3 - Queue Worker :**
```bash
cd backend
php artisan queue:work redis --tries=3
```

**Terminal 4 - Frontend :**
```bash
cd frontend
npm run dev
```

L'application sera accessible sur :
- Frontend : http://localhost:3000
- Backend API : http://localhost:8000
- Reverb WebSocket : ws://localhost:8080

## 📁 Structure du Projet

```
sia/
├── backend/                    # API Laravel
│   ├── app/
│   │   ├── Http/
│   │   │   └── Controllers/    # Contrôleurs API
│   │   ├── Models/             # Modèles Eloquent
│   │   ├── Services/           # Services métier
│   │   │   ├── AI/
│   │   │   │   ├── GroqService.php
│   │   │   │   ├── ImoleService.php
│   │   │   │   └── PromptBuilderService.php
│   │   │   └── Processing/
│   │   │       └── PipelineService.php
│   │   └── Jobs/               # Jobs de queue
│   ├── database/
│   │   ├── migrations/
│   │   └── seeders/
│   ├── routes/
│   │   └── api.php
│   └── config/
│       ├── ai.php
│       ├── services.php
│       └── reverb.php
│
├── frontend/                   # Application Next.js
│   ├── app/
│   │   ├── (auth)/            # Routes authentification
│   │   ├── (dashboard)/       # Routes dashboard
│   │   ├── (landing)/         # Landing page
│   │   └── onboarding/        # Onboarding 4 étapes
│   ├── components/
│   │   ├── ui/                # shadcn/ui components
│   │   ├── landing/           # Composants landing
│   │   ├── comic/             # Lecteur BD
│   │   └── quiz/              # Interface quiz
│   ├── lib/
│   │   ├── api.ts             # Client API
│   │   ├── reverb.ts          # Client WebSocket
│   │   └── utils.ts
│   └── styles/
│       └── globals.css        # Design system
│
├── docs/                       # Documentation
│   └── api/                   # OpenAPI/Swagger
│
└── README.md
```

## 🎨 Design System

### Couleurs
- **Primaire** : #2563EB (Bleu SIA)
- **Secondaire** : #4F46E5 (Indigo Narratif)
- **Accent** : #7C3AED (Violet Créatif)
- **Cyan** : #06B6D4 (États actifs)

### Dégradé Signature
```css
background: linear-gradient(135deg, #2563EB 0%, #4F46E5 45%, #7C3AED 100%);
```

### Typographie
- **Titres** : Space Grotesk
- **Texte** : Inter
- **Code** : JetBrains Mono

## 🔄 Pipeline Pédagogique

1. **Import** : PDF ou texte collé
2. **Extraction** : Extraction du texte (backend)
3. **Résumé** : Génération via Groq
4. **Histoire** : Transformation en récit pédagogique
5. **Validation** : L'utilisateur peut éditer l'histoire
6. **Scènes** : Découpage en 8 scènes
7. **Images** : Génération via Imole API
8. **Assemblage** : Création de la BD finale (PDF)
9. **Quiz** : Génération automatique avec feedback

Chaque étape est un job Laravel indépendant, avec streaming temps réel via Reverb.

## 🔐 Sécurité

- Rate limiting sur les routes IA/Imole
- Validation stricte des PDF (10 Mo max)
- Clés API uniquement dans .env (jamais versionnées)
- Audit logs pour accès aux données sensibles
- Purge automatique des données inactives (RGPD)

## 🧪 Tests

```bash
# Backend
cd backend
php artisan test

# Frontend
cd frontend
npm run test
```

## 📊 Endpoints API Principaux

### Authentification
- `POST /api/register`
- `POST /api/login`
- `POST /api/logout`
- `GET /api/user`

### Profil & Onboarding
- `GET /api/user/profile`
- `PUT /api/user/profile`
- `POST /api/onboarding/step`
- `GET /api/user/stats`

### Cours
- `POST /api/courses` (import PDF/texte)
- `GET /api/courses`
- `GET /api/courses/{id}`
- `DELETE /api/courses/{id}`

### Pipeline
- `POST /api/courses/{id}/process` (démarrer le pipeline)
- `GET /api/courses/{id}/status` (état du traitement)

### BD & Quiz
- `GET /api/comics/{id}`
- `GET /api/quizzes/{courseId}`
- `POST /api/quizzes/{id}/submit`
- `POST /api/courses/{id}/feedback`

## 📝 Variables d'Environnement Requises

### Backend (.env)
```env
APP_NAME=SIA
APP_ENV=local
APP_KEY=
APP_DEBUG=true
APP_URL=http://localhost:8000

DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=sia
DB_USERNAME=root
DB_PASSWORD=

REDIS_HOST=127.0.0.1
REDIS_PASSWORD=null
REDIS_PORT=6379

GROQ_API_KEY=
IMOLE_API_KEY=

R2_ACCOUNT_ID=
R2_ACCESS_KEY_ID=
R2_SECRET_ACCESS_KEY=
R2_BUCKET=sia-storage
R2_URL=

REVERB_APP_ID=sia-app
REVERB_APP_KEY=
REVERB_APP_SECRET=
REVERB_HOST=localhost
REVERB_PORT=8080
REVERB_SCHEME=http

QUEUE_CONNECTION=redis
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_REVERB_HOST=localhost
NEXT_PUBLIC_REVERB_PORT=8080
NEXT_PUBLIC_REVERB_KEY=
NEXT_PUBLIC_REVERB_SCHEME=http
```

## 🚢 Déploiement Production

### Frontend (Vercel)
```bash
cd frontend
vercel --prod
```

### Backend
Suivre les instructions de déploiement de votre hébergeur (Railway, Render, VPS).

N'oubliez pas :
- Configurer les variables d'environnement
- Exécuter les migrations
- Démarrer le worker de queue
- Démarrer Laravel Reverb

## 📄 Licence

Propriétaire - Tous droits réservés

## 👥 Contributeurs

SIA Team

---

**SIA — Story Intelligence Academy**  
Transform your knowledge into stories.
