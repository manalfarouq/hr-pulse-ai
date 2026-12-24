# Fiche du modèle : salaire d'une offre

| | |
|---|---|
| Type | TF-IDF (500 mots) et régression Ridge, avec scikit-learn |
| Entrée | Titre et description de l'offre, en anglais |
| Sortie | Salaire annuel en dollars, avec `mean_error_usd` et `reliable` |
| Mesure | Validation croisée en 5 plis sur 672 offres, copies d'une même annonce dans le même pli |
| Code | [predictor.py](../backend/app/services/predictor.py) |

## Usage prévu

Montrer une chaîne complète : données, entraînement, mesure, API, interface. **À ne pas utiliser** pour négocier, recruter ou fixer un salaire.

## Résultats

| Sur des offres jamais vues | Erreur moyenne | R² |
|---|---|---|
| Modèle | 28 764 $ | -0,05 |
| Salaire médian, sans modèle | 26 655 $ | -0,07 |

`reliable` vaut `false` tant que le modèle ne bat pas le salaire médian. Avec de meilleures données, il passe à `true` sans changer le code.

## Ce qui a été essayé

Une régularisation plus forte, et une forêt aléatoire sur le lieu, le secteur, la taille et les revenus de l'entreprise. Aucun gain. [La décision](adr/0001-publier-l-erreur-du-modele.md).
