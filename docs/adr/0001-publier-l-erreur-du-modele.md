# 1. Publier l'erreur du modèle avec chaque estimation

- Statut : accepté
- Date : 24 décembre 2026

## Contexte

Le modèle de salaire était mesuré sur les offres qui avaient servi à l'entraîner : MAE de 23 721 $ et R² de 0,30. Ce score ne dit rien des offres nouvelles.

Mesuré sur des offres jamais vues, le modèle fait moins bien que le salaire médian : 28 764 $ d'erreur contre 26 655 $. D'autres essais n'ont rien changé : une régularisation plus forte, ou une forêt aléatoire sur le lieu, le secteur, la taille et les revenus de l'entreprise.

La cause est dans les données : 30 fourchettes de salaire estimées par Glassdoor pour 672 offres, et jusqu'à cinq salaires différents pour une même annonce.

## Alternatives

1. Retirer l'estimation. Honnête, mais la chaîne complète (entraînement, API, interface) disparaît avec elle.
2. Chercher un modèle plus complexe. Il n'y a pas de signal à apprendre.
3. Garder l'estimation et dire clairement ce qu'elle vaut.

## Décision

L'option 3. `python main.py train` mesure le modèle par validation croisée et le compare au salaire médian. Le résultat est enregistré avec le modèle. L'API renvoie `mean_error_usd` et `reliable`, et l'interface les affiche.

## Conséquences

- Personne ne peut prendre l'estimation pour une valeur sûre.
- Avec de meilleures données, `reliable` passe à vrai sans changer le code.
