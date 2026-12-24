# Guide d'utilisation

- [Traiter tes offres](#traiter-tes-offres)
- [Sans Docker](#sans-docker)
- [Variables d'environnement](#variables-denvironnement)
- [Routes de l'API](#routes-de-lapi)
- [Base Azure SQL avec Terraform](#base-azure-sql-avec-terraform)

## Traiter tes offres

Il faut Python 3.11 ou plus récent et [uv](https://docs.astral.sh/uv/getting-started/installation/).

1. Installer les dépendances : `uv sync --frozen`.
2. Placer un fichier CSV dans `data/raw/jobs.csv`, avec au moins `Job Title`, `Salary Estimate` (par exemple `$137K-$171K`) et `Job Description`. Les données ne sont pas dans ce dépôt.
3. Entraîner et mesurer le modèle : `uv run python main.py train`. Il écrit `models/salary_model.pkl`. Sans ce fichier, `/predict/salary` répond `503`.
4. Extraire les compétences des 100 premières offres, avec une ressource Azure AI Language : `docker compose up -d postgres`, puis `uv run python main.py ingest`, avec `localhost:5433` dans `DATABASE_URL`.

## Sans Docker

```bash
# Terminal 1 : API
uv run uvicorn backend.app.main:app --reload --port 8001

# Terminal 2 : interface, avec Node.js 20 ou plus récent, sur http://localhost:5173
cd frontend && npm install && npm run dev
```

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

## Routes de l'API

### État

| Méthode | Route     | Description                  |
|---------|-----------|------------------------------|
| GET     | `/health` | Statut API + base de données |

### Authentification

| Méthode | Route            | Description                     | Jeton |
|---------|------------------|---------------------------------|------|
| POST    | `/auth/register` | Créer un compte                 | non |
| POST    | `/auth/login`    | Connexion → retourne JWT        | non |
| POST    | `/auth/logout`   | Déconnexion (stateless)         | oui |
| GET     | `/auth/me`       | Infos de l'utilisateur connecté | oui |

### Offres

| Méthode | Route                   | Description                        | Jeton |
|---------|-------------------------|------------------------------------|------|
| GET     | `/jobs/`                | Liste des offres d'emploi          | non |
| GET     | `/jobs/{job_id}`        | Une offre                          | non |
| GET     | `/jobs/search/?skill=…` | Offres demandant une compétence    | non |

Les offres sont ajoutées par la commande d'ingestion, pas par l'API.

### Prédiction

| Méthode | Route             | Description                                        | Jeton |
|---------|-------------------|----------------------------------------------------|------|
| POST    | `/predict/salary` | Estimer le salaire et repérer les compétences      | oui |

> La documentation interactive complète est disponible sur **http://localhost:8001/docs** (Swagger UI).

### Exemple : créer un compte

```bash
curl -X POST http://localhost:8001/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "username": "johndoe", "password": "motdepasse123"}'
```

### Exemple : se connecter

```bash
curl -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "motdepasse123"}'
# Réponse : {"access_token": "eyJ...", "token_type": "bearer"}
```

### Exemple : estimer un salaire

```bash
curl -X POST http://localhost:8001/predict/salary \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"job_title": "Data Engineer", "description": "Python, SQL and Spark pipelines"}'
```

## Base Azure SQL avec Terraform

Facultatif : l'application utilise PostgreSQL. Terraform 1.7 ou plus récent crée une base Azure SQL serverless sur un serveur SQL **déjà existant** (`sql_server_name`). La ressource Azure AI Language se crée à la main dans le portail.

```bash
cd infra/
cp terraform.tfvars.example terraform.tfvars   # puis remplir les valeurs
terraform init
terraform plan
terraform apply
```
