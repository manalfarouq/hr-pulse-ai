# Architecture

| Vue | Question |
|---|---|
| [Conteneurs](#conteneurs) | De quoi le système est-il fait ? |
| [Flux de données](#flux-de-données) | Comment passe-t-on du fichier CSV à une estimation ? |
| [Déploiement](#déploiement) | Où tourne chaque conteneur ? |

Contour violet : modèle et IA. Bleu : services. Vert : données. Tirets : élément externe, ou commande lancée à la main.

## Conteneurs

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="container-dark.svg">
  <img src="container-light.svg" alt="L'utilisateur passe par l'interface React, qui appelle l'API FastAPI avec un jeton JWT. L'API lit le modèle scikit-learn et PostgreSQL. Les commandes ingest et train, lancées à la main, utilisent Azure AI Language et entraînent le modèle.">
</picture>

Le modèle est un composant de l'API, pas un conteneur : il tourne dans son processus.

L'API n'appelle jamais Azure : l'extraction des compétences se fait avant, avec `ingest`.

## Flux de données

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="data-flow-dark.svg">
  <img src="data-flow-light.svg" alt="Le fichier jobs.csv est nettoyé. Une branche extrait les compétences des 100 premières offres avec Azure et les enregistre dans PostgreSQL. L'autre mesure le modèle par validation croisée, puis l'entraîne sur toutes les offres pour l'API.">
</picture>

Le modèle ne fait pas mieux que le salaire médian. L'estimation contient donc son erreur moyenne.

## Déploiement

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="deployment-dark.svg">
  <img src="deployment-light.svg" alt="Docker Compose lance trois conteneurs sur un même réseau : nginx, FastAPI et PostgreSQL. Le modèle est un volume en lecture seule. Azure AI Language et la base Azure SQL créée par Terraform sont facultatifs et à part.">
</picture>

PostgreSQL n'est ouvert que sur la machine hôte (`127.0.0.1`).

## Décisions techniques

- [Publier l'erreur du modèle avec chaque estimation](../adr/0001-publier-l-erreur-du-modele.md)
- [Extraire les compétences avec Azure hors de l'API](../adr/0002-extraction-des-competences-hors-ligne.md)

## Modifier un schéma

Les sources sont les fichiers `.d2`. Après une modification, lancer `./render.sh` ([D2](https://d2lang.com) 0.7). Icônes : [Lucide](https://lucide.dev) (ISC) et [Simple Icons](https://simpleicons.org) (CC0).
