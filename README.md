# HR-Pulse AI

[![CI](https://github.com/manalfarouq/hr-pulse-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/manalfarouq/hr-pulse-ai/actions/workflows/ci.yml)

> Plateforme d'analyse automatique d'offres d'emploi — Azure AI NER, FastAPI, React/Vite, Terraform, Docker & CI/CD.

---

## Table des matières

- [Vue d'ensemble](#vue-densemble)
- [Architecture](#architecture)
- [Stack technique](#stack-technique)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Variables d'environnement](#variables-denvironnement)
- [Lancer l'application](#lancer-lapplication)
- [API — Endpoints](#api--endpoints)
- [Infrastructure Terraform](#infrastructure-terraform)
- [Tests & Qualité](#tests--qualité)
- [CI/CD](#cicd)
- [Modèle de salaire](#modèle-de-salaire)
- [Limites](#limites)
- [Structure du projet](#structure-du-projet)

---

## Vue d'ensemble

HR-Pulse AI automatise l'analyse d'offres d'emploi de bout en bout pour une startup RH fictive. Le pipeline part d'un fichier CSV brut et enchaîne : nettoyage des données, extraction de compétences par IA (Azure NER), prédiction salariale par ML, exposition via API REST et interface visuelle React.

```
CSV brut → Nettoyage → Azure AI NER → Base SQL → API FastAPI → Frontend React/Vite
                                                ↘ ML (prédiction salaire)
```

![Studio de prédiction : une offre inventée, l'estimation avec son erreur moyenne et les compétences trouvées](docs/images/estimation.png)

---

## Architecture

### Vue globale

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture/container-dark.svg">
  <img src="docs/architecture/container-light.svg" alt="L'utilisateur passe par l'interface React, qui appelle l'API FastAPI avec un jeton JWT. L'API lit le modèle scikit-learn et PostgreSQL. Les commandes ingest et train, lancées à la main, utilisent Azure AI Language et entraînent le modèle.">
</picture>

[Toutes les vues](docs/architecture/README.md) : conteneurs, flux de données et déploiement.

Les choix importants sont expliqués dans [docs/adr](docs/adr).

### Pipeline de données

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture/data-flow-dark.svg">
  <img src="docs/architecture/data-flow-light.svg" alt="Le fichier jobs.csv est nettoyé. Une branche extrait les compétences des 100 premières offres avec Azure et les enregistre dans PostgreSQL. L'autre mesure le modèle par validation croisée, puis l'entraîne sur toutes les offres pour l'API.">
</picture>

### Architecture d'authentification (JWT)

```
Client (React)
  │
  ├─ POST /auth/register ──▶ Création compte (hash bcrypt) ──▶ PostgreSQL
  │
  ├─ POST /auth/login ─────▶ Vérification password ──────────▶ JWT Access Token
  │                                                                    │
  ├─ GET  /auth/me ────────▶ Bearer Token ───▶ Decode JWT ────▶ User info
  │
  └─ POST /auth/logout ────▶ Bearer Token ───▶ 200 OK (stateless)
```

### Infrastructure Azure (Terraform)

Terraform crée une base Azure SQL serverless sur un serveur SQL **déjà existant**. La ressource Azure AI Language se crée à la main dans le portail Azure. L'application Docker Compose utilise PostgreSQL et n'a pas besoin de Terraform.

### CI/CD GitHub Actions

Quatre jobs : Ruff, tests Python, frontend, puis la pile Docker complète. Détails dans [CI/CD](#cicd).

---

## Stack technique

| Couche          | Technologie                         |
|-----------------|-------------------------------------|
| Backend         | FastAPI, SQLAlchemy, Pydantic        |
| Auth            | JWT (PyJWT), bcrypt  |
| ML              | scikit-learn, pandas                 |
| IA              | Azure AI Language (NER)              |
| Base de données | PostgreSQL (psycopg2)                |
| Frontend        | React 19, Vite, TailwindCSS          |
| Infra           | Terraform, Azure                     |
| Conteneurs      | Docker, Docker Compose               |
| Qualité         | Ruff, Pytest, ESLint                 |
| CI/CD           | GitHub Actions                       |
| Dépendances     | uv (Python), npm (Node)              |

---

## Prérequis

- Python **3.11+**
- Node.js **20+**
- [uv](https://github.com/astral-sh/uv) — gestionnaire de dépendances Python
- Docker & Docker Compose
- Une ressource Azure AI Language, seulement pour l'ingestion
- Terraform >= 1.7 et Azure CLI (`az`), seulement pour la base Azure SQL (optionnel)

### Installer uv

```bash
curl -Ls https://astral.sh/uv/install.sh | sh
```

---

## Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/manalfarouq/hr-pulse-ai.git
cd hr-pulse-ai
```

### 2. Installer les dépendances Python (backend)

```bash
uv sync --frozen
```

### 3. Installer les dépendances Node (frontend)

```bash
cd frontend && npm install && cd ..
```

### 4. Configurer les variables d'environnement

```bash
cp .env.example .env
# Remplir les valeurs dans .env
```

### 5. Ajouter les données

Le jeu de données n'est pas versionné. Placer un CSV dans `data/raw/jobs.csv` avec au moins ces colonnes : `Job Title`, `Salary Estimate` (ex. `$137K-$171K`) et `Job Description`.

### 6. Entraîner le modèle ML

```bash
uv run python main.py train
# Mesure le modèle, puis génère models/salary_model.pkl
```

Sans ce fichier, l'API démarre, mais `/predict/salary` répond `503`.

### 7. Ingérer les offres (optionnel, nécessite Azure AI Language)

Lancer d'abord la base avec `docker compose up -d postgres`, et utiliser `localhost:5433` dans `DATABASE_URL`.

```bash
uv run python main.py ingest
# Extrait les compétences des 100 premières offres et les enregistre en base
```

---

## Variables d'environnement

Crée un fichier `.env` à la racine (ne jamais commiter ce fichier) :

```env
# PostgreSQL de Docker Compose (hors Docker : localhost:5433)
POSTGRES_USER=hrpulse
POSTGRES_PASSWORD=change_me
POSTGRES_DB=hrpulsedb
DATABASE_URL=postgresql://hrpulse:change_me@postgres:5432/hrpulsedb

# Azure AI Language, seulement pour l'ingestion
AZURE_LANGUAGE_ENDPOINT=https://<resource>.cognitiveservices.azure.com/
AZURE_LANGUAGE_KEY=your_key_here

# JWT
SECRET_KEY=<au moins 32 caractères>
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

> Générer une `SECRET_KEY` sécurisée : `openssl rand -hex 32`

L'adresse de l'API utilisée par le frontend est fixée à la compilation par `VITE_API_URL` (par défaut `http://localhost:8001`). Pour un autre site, ajouter son adresse à `CORS_ORIGINS`.

---

## Lancer l'application

### Avec Docker Compose (recommandé)

```bash
docker compose up --build
```

| Service  | URL                        |
|----------|----------------------------|
| API      | http://localhost:8001      |
| Docs     | http://localhost:8001/docs |
| Frontend | http://localhost:4173      |

### En local (sans Docker)

```bash
# Terminal 1 — Backend
uv run uvicorn backend.app.main:app --reload --port 8001

# Terminal 2 — Frontend
cd frontend && npm run dev
# Accessible sur http://localhost:5173
```

---

## API — Endpoints

### Health

| Méthode | Route     | Description                  |
|---------|-----------|------------------------------|
| GET     | `/health` | Statut API + base de données |

### Authentification

| Méthode | Route            | Description                     | Auth |
|---------|------------------|---------------------------------|------|
| POST    | `/auth/register` | Créer un compte                 | —    |
| POST    | `/auth/login`    | Connexion → retourne JWT        | —    |
| POST    | `/auth/logout`   | Déconnexion (stateless)         | ✅   |
| GET     | `/auth/me`       | Infos de l'utilisateur connecté | ✅   |

### Jobs

| Méthode | Route                   | Description                        | Auth |
|---------|-------------------------|------------------------------------|------|
| GET     | `/jobs/`                | Liste des offres d'emploi          | —    |
| GET     | `/jobs/{job_id}`        | Une offre                          | —    |
| GET     | `/jobs/search/?skill=…` | Offres demandant une compétence    | —    |

Les offres sont ajoutées par la commande d'ingestion, pas par l'API.

### Prédiction

| Méthode | Route             | Description                                        | Auth |
|---------|-------------------|----------------------------------------------------|------|
| POST    | `/predict/salary` | Estimer le salaire et repérer les compétences      | ✅   |

> La documentation interactive complète est disponible sur **http://localhost:8001/docs** (Swagger UI).

#### Exemple — Register

```bash
curl -X POST http://localhost:8001/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "username": "johndoe", "password": "motdepasse123"}'
```

#### Exemple — Login

```bash
curl -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "motdepasse123"}'
# Réponse : {"access_token": "eyJ...", "token_type": "bearer"}
```

#### Exemple — Prédiction salaire

```bash
curl -X POST http://localhost:8001/predict/salary \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"job_title": "Data Engineer", "description": "Python, SQL and Spark pipelines"}'
```

---

## Infrastructure Terraform

```bash
cd infra/
cp terraform.tfvars.example terraform.tfvars   # puis remplir les valeurs
terraform init
terraform plan
terraform apply
```

Ressource créée : une base Azure SQL serverless, sur un serveur existant (`sql_server_name`).

---

## Tests & Qualité

### Linting Python

```bash
uv run ruff check backend/ tests/
```

### Linting JavaScript

```bash
cd frontend && npm run lint
```

### Tests unitaires

```bash
uv run pytest tests/ -v
```

Les tests lancent l'API complète sur une base SQLite en mémoire. Ils n'ont besoin ni d'Azure ni de secrets.

---

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`) se déclenche à chaque pull request et à chaque push vers `main`, `develop` et `feature/**` :

1. **lint** : Ruff
2. **tests** : Pytest, avec au moins 85 % du code couvert
3. **frontend** : ESLint et compilation
4. **docker** : lance PostgreSQL, l'API et le frontend, puis vérifie qu'ils répondent

Aucun secret GitHub n'est nécessaire.

---

## Modèle de salaire

**Ce modèle ne prédit pas le salaire.** Il ne fait pas mieux que de répondre toujours le salaire médian.

| Sur des offres jamais vues | Erreur moyenne (MAE) | R² |
|---|---|---|
| Modèle (TF-IDF et Ridge) | 28 764 $ | -0,05 |
| Salaire médian, sans modèle | 26 655 $ | -0,07 |

Mesuré sur 672 offres, par validation croisée en 5 plis, en gardant les copies d'une même annonce dans le même pli.

Les données l'expliquent. Les salaires ne prennent que 30 valeurs différentes, des fourchettes estimées par Glassdoor. Une même annonce y apparaît avec plusieurs salaires, jusqu'à cinq. Le lieu, le secteur et la taille de l'entreprise n'aident pas non plus.

L'API renvoie donc l'erreur moyenne avec chaque estimation, et `reliable: false` tant que le modèle ne bat pas le salaire médian. L'interface l'affiche. [La décision complète](docs/adr/0001-publier-l-erreur-du-modele.md).

### Temps de réponse

| Requête | Médiane | P95 |
|---|---|---|
| `/health` | 2,6 ms | 3,8 ms |
| `/jobs/`, 50 offres | 5,1 ms | 6,1 ms |
| `/predict/salary`, offre de 3 389 caractères | 9,9 ms | 13,2 ms |

Mesuré le 24 décembre 2026 sur 200 requêtes successives, avec PostgreSQL 16 et sur processeur seul (4 cœurs, 2,1 GHz), sans le réseau.

---

## Limites

- L'estimation du salaire n'est pas fiable (voir ci-dessus). Il faudrait de vrais salaires, pas des fourchettes estimées.
- Seules les 100 premières offres passent par Azure, pour limiter le coût. La justesse des compétences extraites n'a pas été mesurée.
- Les compétences affichées avec une estimation viennent d'une liste de mots en anglais, pas d'Azure.
- La déconnexion efface le jeton dans le navigateur, mais il reste valable jusqu'à son expiration.
- Il n'y a pas de limite au nombre d'essais de connexion.

---

## Structure du projet

```
hr-pulse-ai/
├── .github/
│   └── workflows/
│       └── ci.yml                  # Pipeline CI/CD
├── backend/
│   └── app/
│       ├── core/
│       │   ├── config.py           # Settings (Pydantic BaseSettings)
│       │   └── security.py         # JWT + hash password
│       ├── database/
│       │   └── database.py         # Engine SQLAlchemy + get_db
│       ├── models/
│       │   ├── base.py             # Base SQLAlchemy commune
│       │   ├── models.py           # Modèles SQLAlchemy (jobs)
│       │   └── user.py             # Modèle SQLAlchemy User
│       ├── routes/
│       │   ├── routes_auth.py      # /auth/register /login /logout /me
│       │   ├── routes_jobs.py      # /jobs
│       │   └── routes_predict.py   # /predict
│       ├── schemas/
│       │   ├── models_schema.py    # Schémas Pydantic (jobs)
│       │   └── auth_schema.py      # Schémas Pydantic (auth)
│       ├── services/
│       │   ├── db_service.py       # Requêtes DB
│       │   ├── ingestion.py        # Nettoyage CSV
│       │   ├── ner_service.py      # Azure AI NER
│       │   └── predictor.py        # Modèle ML salaire
│       └── main.py                 # Entrée FastAPI
├── data/
│   └── raw/
│       └── jobs.csv                # Données brutes (non versionnées)
├── frontend/                       # React 19 + Vite + TailwindCSS
│   ├── public/
│   │   └── vite.svg
│   ├── src/
│   │   ├── App.jsx                 # Composant principal (Hero, Pipeline, Predict...)
│   │   ├── App.css
│   │   ├── main.jsx                # Entrée React
│   │   └── index.css               # Styles globaux + TailwindCSS
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── eslint.config.js
├── infra/
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
├── models/
│   └── salary_model.pkl            # Modèle ML entraîné (non versionné)
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_ingestion.py
│   └── test_predictor.py
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── init.sql                        # Tables et offres d'exemple
├── Dockerfile.backend
├── main.py
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Contribuer

Pour contribuer, voir [CONTRIBUTING.md](CONTRIBUTING.md). Pour signaler un problème de sécurité, voir [SECURITY.md](SECURITY.md).

## Licence

[MIT](LICENSE). Auteure : Manal Farouqi.
