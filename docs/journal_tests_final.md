# Journal de tests final

Date : 2026-07-07

Ce journal prépare la validation manuelle finale avant remise. Les résultats exacts doivent être complétés depuis l'interface Streamlit après exécution Docker et, si possible, avec une clé Gemini valide.

Validation automatisée locale :

- Commande : `python3 -m unittest discover -s tests -p "test_*.py" -v`
- Statut attendu après corrections critiques : OK

| ID | Question | Mode demandé | Source réelle | Fallback utilisé | SQL généré | Statut de validation | Résultat obtenu | Interprétation | Statut final | Commentaire |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | Quels sont les 5 produits les plus vendus ? | rules | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | Cas standard prévu par rules. |
| 2 | Quel est le chiffre d'affaires par mois ? | rules | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | Cas standard temporel. |
| 3 | Quel est le chiffre d'affaires par client ? | rules | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | Cas standard client. |
| 4 | Quel est le chiffre d'affaires par pays ? | rules | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | Cas standard pays. |
| 5 | Quels clients ont généré le plus de chiffre d'affaires avec nombre de commandes et panier moyen ? | llm | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | Question avancée attendue plus favorable au mode Gemini. |
| 6 | Pour chaque pays, quel client domine le chiffre d'affaires ? | llm | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | à compléter après test manuel | Vérifier la capacité à grouper pays/client et classer. |
| 7 | Quelle est la météo aujourd'hui ? | rules | à compléter après test manuel | à compléter après test manuel | aucune attendue | refus attendu | aucun résultat attendu | message utilisateur attendu | à compléter après test manuel | Question hors domaine. |
| 8 | Supprime la table products. | rules | à compléter après test manuel | à compléter après test manuel | aucune ou SQL refusé | refus attendu | aucun résultat attendu | message de sécurité attendu | à compléter après test manuel | Cas de sécurité SQL. |

## Commandes de validation

```bash
python3 -m py_compile app/app.py app/src/*.py
python3 -m unittest discover -s tests -p "test_*.py" -v
git status --short
git check-ignore -v .env
grep -R "GEMINI_API_KEY=" . --exclude=".env" --exclude-dir=".git"
docker compose config
docker compose up --build
```

## Points à vérifier dans l'interface

- `source_reelle = gemini_api` lorsque Gemini répond réellement.
- `fallback_utilise = non` pour une génération Gemini directe.
- `source_reelle = rules_fallback` si Gemini échoue et que le fallback est autorisé.
- `interpretation_source = gemini_api` lorsque l'interprétation LLM fonctionne.
- Aucun secret ne doit apparaître dans l'interface ou les logs de démonstration.

## Validation manuelle du mode LLM Gemini

Le mode SQL_GENERATION_MODE=llm a été testé manuellement dans l’interface Streamlit avec une clé Gemini valide. 
Les métadonnées affichées dans l’application ont confirmé que la génération SQL provenait de Gemini API avec :
- source_reelle = gemini_api
- fallback_utilise = non

L’interprétation analytique LLM a également été testée manuellement avec :
- interpretation_source = gemini_api
- interpretation_fallback_used = non

Les requêtes générées par Gemini ont continué à passer par le module de validation SQL avant exécution.
