# HR-Pulse AI

[![CI](https://github.com/manalfarouq/hr-pulse-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/manalfarouq/hr-pulse-ai/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB)](https://www.python.org/)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-4F5B6B)](LICENSE)

**Des centaines d'offres d'emploi en texte libre ne disent pas quelles compétences sont demandées. Cette plateforme les extrait, les range et les rend consultables.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg">
  <img src="docs/assets/workflow-light.svg" alt="Animation : les offres sont nettoyées. Une branche extrait les compétences avec Azure et les range dans PostgreSQL. L'autre entraîne un modèle de salaire et mesure son erreur. L'interface affiche les deux.">
</picture>

## Vue d'ensemble

| Partie | État |
|---|---|
| **Traitement des offres** : nettoyage, compétences avec Azure AI Language, PostgreSQL, API, interface React | Fonctionne de bout en bout |
| **Estimation du salaire** : TF-IDF et Ridge | **Pas fiable** : ne fait pas mieux que le salaire médian |

Le salaire reste affiché avec son erreur moyenne et la mention « non fiable ». Le modèle montre une chaîne complète, et ce qu'elle doit dire quand les données ne suffisent pas.

Le projet part d'une startup RH fictive.

## Démonstration

![Studio de prédiction : une offre inventée, l'estimation avec son erreur moyenne et les compétences trouvées](docs/images/estimation.png)

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture/container-dark.svg">
  <img src="docs/architecture/container-light.svg" alt="L'utilisateur passe par l'interface React, qui appelle l'API FastAPI avec un jeton JWT. L'API lit le modèle scikit-learn et PostgreSQL. Les commandes ingest et train, lancées à la main, utilisent Azure AI Language et entraînent le modèle.">
</picture>

[Toutes les vues](docs/architecture/README.md) : conteneurs, flux de données et déploiement.

## Démarrage rapide

Il faut Docker. L'application démarre avec quelques offres d'exemple, sans Azure.

```bash
git clone https://github.com/manalfarouq/hr-pulse-ai.git
cd hr-pulse-ai
cp .env.example .env      # puis POSTGRES_PASSWORD et SECRET_KEY (openssl rand -hex 32)
docker compose up --build
```

L'interface est sur http://localhost:4173 et l'API sur http://localhost:8001/docs. L'estimation du salaire répond `503` tant que le modèle n'est pas entraîné : pour cela, et pour traiter tes propres offres, suis le [guide d'utilisation](docs/utilisation.md).

## Résultats

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/resultats-dark.svg">
  <img src="docs/assets/resultats-light.svg" alt="Erreur moyenne sur des offres jamais vues : 28 764 $ pour le modèle, 26 655 $ pour le salaire médian.">
</picture>

Les données l'expliquent : 30 fourchettes de salaire différentes pour 672 offres, estimées par Glassdoor, et jusqu'à cinq salaires pour une même annonce. L'API renvoie donc `mean_error_usd` et `reliable: false`. [Fiche du modèle](docs/model-card.md) · [Fiche des données](docs/data-card.md)

| Requête | Médiane | p95 |
|---|---|---|
| `/health` | 2,6 ms | 3,8 ms |
| `/jobs/`, 50 offres | 5,1 ms | 6,1 ms |
| `/predict/salary`, offre de 3 389 caractères | 9,9 ms | 13,2 ms |

Mesuré le 24 décembre 2026 sur 200 requêtes successives, avec PostgreSQL 16, sur processeur seul (4 cœurs, 2,1 GHz) et sans le réseau.

## Décisions techniques

| Décision | Pourquoi |
|---|---|
| [Publier l'erreur avec chaque estimation](docs/adr/0001-publier-l-erreur-du-modele.md) | Personne ne doit prendre l'estimation pour une valeur sûre |
| [Azure hors de l'API](docs/adr/0002-extraction-des-competences-hors-ligne.md) | L'API démarre sans clé, et le coût est connu d'avance |

## Tests et qualité

```bash
uv run pytest tests/
uv run ruff check backend/ tests/
cd frontend && npm run lint
```

Les tests lancent l'API complète sur une base SQLite, sans Azure ni secrets. À chaque pull request, GitHub Actions vérifie le code, exige 85 % de couverture, compile l'interface et démarre toute la pile Docker.

## Limites

- L'estimation du salaire n'est pas fiable. Il faudrait de vrais salaires, pas des fourchettes estimées.
- Seules les 100 premières offres passent par Azure, pour limiter le coût. La justesse des compétences extraites n'a pas été mesurée.
- Pour une offre saisie dans l'interface, les compétences viennent d'une liste de mots en anglais, pas d'Azure.
- Après une déconnexion, le jeton reste valable jusqu'à son expiration. Le nombre d'essais de connexion n'est pas limité.

## Documentation

[Guide d'utilisation](docs/utilisation.md) · [Architecture](docs/architecture/README.md) · [Changements](CHANGELOG.md) · [Contribuer](CONTRIBUTING.md) · [Sécurité](SECURITY.md)

## Licence

[MIT](LICENSE), Manal Farouqi.
