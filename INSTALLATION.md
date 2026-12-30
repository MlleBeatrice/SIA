# Guide d'installation SIA

## Prérequis

- PHP 8.2+ avec extensions : mbstring, xml, curl, zip, gd, fileinfo
- Composer (https://getcomposer.org/download/)
- Node.js 18+ et npm
- MySQL 8.0+ ou MariaDB 10.6+
- Redis 7+

## Etape 1 — Backend Laravel

### 1.1 Installer les dépendances PHP

```bash
cd backend
composer install
```

### 1.2 Configurer l'environnement

```bash
cp .env.example .env
php artisan key:generate
```

Ouvrez `backend/.env` et renseignez les valeurs suivantes :

```env
DB_DATABASE=sia
DB_USERNAME=root
DB_PASSWORD=votre_mot_de_passe

GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxx
IMOLE_API_KEY=imole_xxxxxxxxxxxxxxxx

R2_ACCOUNT_ID=xxxxxxxxxxxxxxxx
R2_ACCESS_KEY_ID=xxxxxxxxxxxxxxxx
R2_SECRET_ACCESS_KEY=xxxxxxxxxxxxxxxx
R2_BUCKET=sia-storage
R2_URL=https://pub-xxxxx.r2.dev
R2_ENDPOINT=https://xxxxxxxx.r2.cloudflarestorage.com

REVERB_APP_KEY=votre_cle_reverb
REVERB_APP_SECRET=votre_secret_reverb

FRONTEND_URL=http://localhost:3000
```

### 1.3 Créer la base de données MySQL

```sql
CREATE DATABASE sia CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 1.4 Exécuter les migrations et les seeders

```bash
php artisan migrate
php artisan db:seed
```

### 1.5 Démarrer les services backend

Ouvrez quatre terminaux séparés :

**Terminal 1 — API Laravel**
```bash
cd backend
php artisan serve
```

**Terminal 2 — Laravel Reverb (WebSocket)**
```bash
cd backend
php artisan reverb:start
```

**Terminal 3 — Worker de queue**
```bash
cd backend
php artisan queue:work redis --tries=3 --sleep=3
```

**Terminal 4 — Logs en direct (optionnel)**
```bash
cd backend
php artisan pail
```

## Etape 2 — Frontend Next.js

### 2.1 Installer les dépendances Node

```bash
cd frontend
npm install
```

### 2.2 Configurer l'environnement

```bash
cp .env.example .env.local
```

Ouvrez `frontend/.env.local` et renseignez :

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_REVERB_HOST=localhost
NEXT_PUBLIC_REVERB_PORT=8080
NEXT_PUBLIC_REVERB_KEY=votre_cle_reverb
NEXT_PUBLIC_REVERB_SCHEME=http
```

La valeur de `NEXT_PUBLIC_REVERB_KEY` doit être identique à `REVERB_APP_KEY` dans le `.env` backend.

### 2.3 Copier le logo

Placez le fichier `logo.png` dans `frontend/public/logo.png`.

### 2.4 Démarrer le frontend

```bash
cd frontend
npm run dev
```

## Etape 3 — Vérification

Une fois tous les services démarrés, ouvrez :

- Frontend : http://localhost:3000
- API Backend : http://localhost:8000/up
- API docs : http://localhost:8000/api/documentation (si Swagger est activé)

Comptes de démonstration créés par le seeder :

| Rôle | Email | Mot de passe |
|------|-------|--------------|
| Étudiant | demo@sia.app | demo-password-change-me |
| Professeur | teacher@sia.app | teacher-password-change-me |

Changez ces mots de passe avant toute mise en production.

## Etape 4 — Déploiement production

### Frontend — Vercel

```bash
cd frontend
npm install -g vercel
vercel --prod
```

Ajoutez les variables d'environnement dans le dashboard Vercel (Settings > Environment Variables).

### Backend — Railway ou VPS

Suivez les étapes :

1. Créer une instance MySQL (Railway, PlanetScale, ou votre VPS)
2. Créer une instance Redis (Upstash free tier ou votre VPS)
3. Déployer le dossier `backend/` sur Railway / Render / VPS
4. Configurer toutes les variables d'environnement
5. Exécuter `php artisan migrate --force`
6. Démarrer Reverb et le worker de queue comme processus persistants (supervisord recommandé)

### Supervisord pour queues et Reverb (VPS)

Exemple de configuration `/etc/supervisor/conf.d/sia.conf` :

```ini
[program:sia-queue]
process_name=%(program_name)s_%(process_num)02d
command=php /var/www/sia/backend/artisan queue:work redis --tries=3 --sleep=3
autostart=true
autorestart=true
numprocs=2
redirect_stderr=true
stdout_logfile=/var/www/sia/backend/storage/logs/queue.log

[program:sia-reverb]
command=php /var/www/sia/backend/artisan reverb:start --port=8080
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/www/sia/backend/storage/logs/reverb.log
```

```bash
supervisorctl reread
supervisorctl update
supervisorctl start sia-queue:*
supervisorctl start sia-reverb
```

## Variables d'environnement — Résumé complet

### Backend (.env)

| Variable | Description | Exemple |
|----------|-------------|---------|
| APP_KEY | Clé Laravel (générée automatiquement) | base64:xxx |
| DB_DATABASE | Nom de la base MySQL | sia |
| DB_USERNAME | Utilisateur MySQL | root |
| DB_PASSWORD | Mot de passe MySQL | |
| REDIS_HOST | Hôte Redis | 127.0.0.1 |
| GROQ_API_KEY | Clé API Groq | gsk_xxx |
| IMOLE_API_KEY | Clé API Imole (ne jamais partager) | imole_xxx |
| R2_ACCOUNT_ID | ID compte Cloudflare | |
| R2_ACCESS_KEY_ID | Clé d'accès R2 | |
| R2_SECRET_ACCESS_KEY | Clé secrète R2 | |
| R2_BUCKET | Nom du bucket R2 | sia-storage |
| REVERB_APP_KEY | Clé Reverb (partagée avec frontend) | |
| REVERB_APP_SECRET | Secret Reverb (backend uniquement) | |
| FRONTEND_URL | URL du frontend pour CORS | https://votre-app.vercel.app |

### Frontend (.env.local)

| Variable | Description | Exemple |
|----------|-------------|---------|
| NEXT_PUBLIC_API_URL | URL de l'API backend | https://api.votre-app.com/api |
| NEXT_PUBLIC_REVERB_HOST | Hôte Reverb | votre-app.com |
| NEXT_PUBLIC_REVERB_PORT | Port Reverb | 8080 |
| NEXT_PUBLIC_REVERB_KEY | Clé Reverb (publique, pas le secret) | |
| NEXT_PUBLIC_REVERB_SCHEME | Protocole | https |

## Dépannage courant

**Erreur CORS**
Vérifiez que `FRONTEND_URL` dans `backend/.env` correspond exactement à l'URL du frontend (sans slash final).

**WebSocket ne se connecte pas**
- Vérifiez que Reverb est bien démarré sur le port configuré
- Vérifiez que `REVERB_APP_KEY` est identique dans le `.env` backend et `NEXT_PUBLIC_REVERB_KEY` dans `.env.local`

**Jobs de queue ne s'exécutent pas**
- Vérifiez que Redis est démarré
- Vérifiez que `QUEUE_CONNECTION=redis` dans `backend/.env`
- Redémarrez le worker : `php artisan queue:work redis`

**PDF extraction échoue**
- Vérifiez que l'extension PHP `fileinfo` est activée
- Vérifiez que `smalot/pdfparser` est installé via Composer
- Les PDFs scannés sans texte sélectionnable ne sont pas supportés en V1
