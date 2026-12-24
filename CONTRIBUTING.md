# Contribuer

1. Ouvre d'abord une issue pour tout changement plus grand qu'une petite correction.
2. Crée une branche depuis `main` : `feat/...`, `fix/...` ou `docs/...`.
3. Lance les vérifications ci-dessous, puis ouvre une pull request qui dit ce qui change et pourquoi.

```bash
uv sync
uv run ruff check backend/ tests/
uv run pytest tests/ --cov=backend --cov-fail-under=85
cd frontend && npm ci && npm run lint && npm run build
```

## Règles

- Les messages de commit suivent [Conventional Commits](https://www.conventionalcommits.org/fr) : `fix(api): ...`.
- Une correction de bug vient avec un test qui échoue sans elle.
- Les tests n'utilisent ni clé d'API ni réseau.
- Un changement du modèle de salaire vient avec le résultat de `python main.py train`, comparé au salaire médian.
- Ne publie jamais de fichier `.env` ni de clé Azure.
