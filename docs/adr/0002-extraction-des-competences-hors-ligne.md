# 2. Extraire les compétences avec Azure hors de l'API

- Statut : accepté
- Date : 24 décembre 2026

## Contexte

Azure AI Language est payant à l'usage et prend du temps à répondre. L'API sert surtout à lire des offres déjà analysées.

## Alternatives

- Appeler Azure à chaque requête : plus de compétences trouvées dans l'interface, mais un coût et une attente à chaque offre, et une clé obligatoire.
- Se passer d'Azure et garder la liste connue : gratuit, mais les compétences absentes de la liste sont perdues.

## Décision

L'extraction se fait une fois, avec `python main.py ingest`. Le résultat est enregistré dans PostgreSQL. Pour une offre saisie dans l'interface, l'API cherche les compétences dans une liste connue, sans Azure.

## Conséquences

- L'API démarre et répond sans clé Azure.
- Le coût est connu d'avance : 100 offres par ingestion.
- Une compétence absente de la liste n'est pas repérée dans l'interface, et la liste est en anglais.
