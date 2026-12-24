# Fiche des données

| | |
|---|---|
| Fichier | `data/raw/jobs.csv`, non versionné |
| Contenu | 672 offres d'emploi en data, en anglais |
| Colonnes utilisées | `Job Title`, `Salary Estimate`, `Job Description` |
| Cible | Milieu de la fourchette `Salary Estimate` |

## Préparation

- Le titre s'arrête à la première ligne.
- `$137K-$171K` devient 154 000 $.
- Une offre sans titre est retirée.

## Limites

- Les fourchettes sont **estimées par Glassdoor** : ce ne sont pas des salaires versés. Il n'y en a que 30 différentes.
- Une même annonce apparaît plusieurs fois, avec jusqu'à cinq salaires différents.
- Les compétences n'ont pas été vérifiées à la main : leur justesse est inconnue.

Le CSV n'est pas redistribué ici. `init.sql` contient quelques offres d'exemple pour démarrer sans lui.
