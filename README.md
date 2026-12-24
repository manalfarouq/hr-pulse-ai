# HR-Pulse AI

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
- [Structure du projet](#structure-du-projet)

---

## Vue d'ensemble

HR-Pulse AI automatise l'analyse d'offres d'emploi de bout en bout pour une startup RH fictive. Le pipeline part d'un fichier CSV brut et enchaîne : nettoyage des données, extraction de compétences par IA (Azure NER), prédiction salariale par ML, exposition via API REST et interface visuelle React.

```
CSV brut → Nettoyage → Azure AI NER → Base SQL → API FastAPI → Frontend React/Vite
                                                ↘ ML (prédiction salaire)
```

---

## Architecture

### Vue globale

```
┌─────────────────────────────────────────────────────────────────┐
│                         HR-Pulse AI                             │
│                                                                 │
│  ┌─────────────┐     ┌──────────────┐     ┌─────────────────┐  │
│  │  React/Vite │────▶│  FastAPI     │────▶│  PostgreSQL     │  │
│  │  :4173      │     │  :8000       │     │  (SQLAlchemy)   │  │
│  └─────────────┘     └──────┬───────┘     └─────────────────┘  │
│                             │                                   │
│                    ┌────────┴────────┐                          │
│                    │                 │                          │
│            ┌───────▼──────┐  ┌───────▼──────┐                  │
│            │ Azure AI     │  │ ML Predictor │                  │
│            │ Language NER │  │ (scikit-learn│                  │
│            └──────────────┘  └──────────────┘                  │
└─────────────────────────────────────────────────────────────────┘
```

### Pipeline de données

```
data/raw/jobs.csv
        │
        ▼
┌───────────────┐
│  ingestion.py │  Nettoyage + normalisation
└───────┬───────┘
        │
        ▼
┌───────────────────┐
│  Azure AI NER     │  Extraction des compétences
│  (ner_service.py) │  ex: "Python", "SQL", "Agile"
└───────┬───────────┘
        │
        ▼
┌───────────────┐
│  PostgreSQL   │  Stockage structuré
│  Table: jobs  │
└───────┬───────┘
        │
        ▼
┌───────────────────┐
│  predictor.py     │  Entraînement modèle salaire
│  salary_model.pkl │  (régression, scikit-learn)
└───────────────────┘
```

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

```
git push
    │
    ▼
┌───────────────────────────────────────┐
│           GitHub Actions              │
│                                       │
│  Job 1: lint                          │
│  └── ruff check backend/ tests/       │
│           │                           │
│           ▼                           │
│  Job 2: tests (needs: lint)           │
│  └── pytest tests/ -v                 │
│           │                           │
│           ▼                           │
│  Job 3: docker (needs: tests)         │
│  └── docker build Dockerfile.backend  │
└───────────────────────────────────────┘
```

---

## Stack technique

| Couche          | Technologie                         |
|-----------------|-------------------------------------|
| Backend         | FastAPI, SQLAlchemy, Pydantic        |
| Auth            | JWT (python-jose), bcrypt (passlib)  |
| ML              | scikit-learn, pandas, numpy          |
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
# Génère models/salary_model.pkl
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
DATABASE_URL=postgresql://hrpulse:hrpulse123@postgres:5432/hrpulsedb

# Azure AI Language
AZURE_LANGUAGE_ENDPOINT=https://<resource>.cognitiveservices.azure.com/
AZURE_LANGUAGE_KEY=your_key_here

# JWT
SECRET_KEY=<valeur générée>
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

> Générer une `SECRET_KEY` sécurisée : `openssl rand -hex 32`

La variable `VITE_API_URL` est injectée automatiquement par Docker Compose dans le conteneur frontend.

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
| POST    | `/predict/salary` | Prédire le salaire et repérer les compétences      | —    |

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

La pipeline GitHub Actions (`.github/workflows/ci.yml`) se déclenche sur chaque push vers `main`, `develop` et `feature/**`.

**3 jobs enchaînés :**

1. **lint** — Ruff vérifie la qualité du code Python
2. **tests** — Pytest valide les fonctionnalités (nécessite `lint`)
3. **docker** — Build de l'image backend (nécessite `tests`)

Aucun secret GitHub n'est nécessaire.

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
├── Dockerfile.frontend
├── main.py
├── pyproject.toml
├── uv.lock
└── README.md
```
