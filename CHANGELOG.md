# Changelog

## 1.0.1 (non publiée)

### Ajouté

- Schémas d'architecture (D2), temps de réponse mesurés, guide de contribution et politique de sécurité.

### Corrigé

- Liens du pied de page vers le code et la documentation de l'API.

## 1.0.0 (2026-12-24)

### Modifié

- Le modèle de salaire est mesuré sur des offres jamais vues. L'ancien score (R² de 0,30) était calculé sur les données d'entraînement. Voir [la décision](docs/adr/0001-publier-l-erreur-du-modele.md).
- `/predict/salary` demande un compte et renvoie l'erreur moyenne du modèle.
- Les clés Azure ne sont plus obligatoires pour démarrer l'API.
- `SECRET_KEY` doit avoir au moins 32 caractères.
- PyJWT et bcrypt remplacent python-jose et passlib. Les mots de passe déjà enregistrés restent valables.
- Images Docker sans droits d'administration, frontend compilé et servi par nginx.

### Ajouté

- Journal des requêtes avec leur durée, `/health` en erreur 503 sans base de données.
- CI : frontend et pile Docker complète.

### Corrigé

- Un mot de passe de plus de 72 octets était coupé sans prévenir. Il est maintenant refusé.
- « C++ » n'était jamais reconnu parmi les compétences.
- Le modèle était relu sur le disque à chaque requête.
- L'interface demandait le contrat et le lieu, qui n'étaient jamais utilisés.
