# Agent Data Analyst - Prototype de stage

## Lancer le projet

```bash
docker compose up --build
```

Ouvrir ensuite : http://localhost:8501

## Arreter le projet

```bash
docker compose down
```

## Reinitialiser la base de donnees

```bash
docker compose down -v
docker compose up --build
```

## Services Docker

- `app` : application Python/Streamlit
- `db` : base de donnees PostgreSQL

## Rapport de projet (résumé des changements récents)

Principales améliorations apportées :

- Correction de l'intégration avec l'API Gemini (format `generateContent`), gestion robuste des erreurs HTTP, et protection de la clé `GEMINI_API_KEY`.
- Ajout d'un mode d'interprétation basé LLM : `app/src/llm_result_interpreter.py` (interprétation en français, sortie JSON strictement formatée).
- Intégration de l'interprétation LLM dans l'interface Streamlit avec basculement contrôlable via `DISABLE_LLM_INTERPRETATION_FALLBACK`.
- Validation SQL étendue : le validateur accepte désormais les CTEs `WITH ... SELECT` tout en rejetant les mots-clés dangereux et les requêtes multi-instructions. Un `LIMIT` est ajouté automatiquement si nécessaire.
- Tests unitaires étendus et nettoyés ; suite locale : 42 tests, OK (voir `docs/journal_tests_final.md`).

Voir `docs/guide_demo.md` pour le guide de démonstration et la validation SQL détaillée.
