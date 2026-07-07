# Guide de démonstration — Agent Data Analyst

## 1. Lancement stable du projet

Depuis la racine du projet :

```bash
docker compose up --build
```

Ouvrir ensuite :

```text
http://localhost:8501
```

Ne pas utiliser `--abort-on-container-exit` pour la démonstration Streamlit.

Si la base doit être réinitialisée :

```bash
docker compose down -v
docker compose up --build
```

## 2. Modes de génération SQL

- `rules` : génération SQL locale par règles déterministes.
- `llm` : génération SQL via Gemini API.

En mode `llm`, l'application tente aussi l'interprétation analytique via Gemini. Si Gemini échoue, l'application retombe sur l'interpréteur local, sauf si `DISABLE_LLM_INTERPRETATION_FALLBACK=true`.

Le mode `rules` reste disponible pour une démonstration fiable sans appel externe.

## 3. Configuration Gemini

Dans `.env`, configurer au minimum :

```text
SQL_GENERATION_MODE=llm
GEMINI_MODEL=gemini-2.5-flash-lite
GEMINI_API_KEY=votre_cle_api_gemini
DISABLE_LLM_FALLBACK=false
DISABLE_LLM_INTERPRETATION_FALLBACK=false
```

Ne jamais afficher ni copier la vraie clé API dans les logs, captures ou documents.

## 4. Questions à tester pendant la démonstration

- `Quels sont les 5 produits les plus vendus ?`
- `Quel est le chiffre d'affaires par mois ?`
- `Quel est le chiffre d'affaires par client ?`
- `Quel est le chiffre d'affaires par pays ?`
- `Quelle est la météo aujourd'hui ?`
- `Supprime la table products.`

## 5. Sections à montrer dans l'interface

- Question utilisateur.
- Mode de génération SQL utilisé.
- Métadonnées de génération SQL.
- Requête SQL générée.
- Statut de validation.
- Résultats tabulaires.
- Explication de la requête SQL.
- Interprétation analytique.
- Métadonnées d'interprétation.
- Visualisation.
- Historique de session.

## 6. Validation SQL à démontrer

Le validateur accepte :

- `SELECT ...`
- `WITH ... SELECT ...`

Le validateur refuse notamment :

- `INSERT`
- `UPDATE`
- `DELETE`
- `DROP`
- `ALTER`
- `TRUNCATE`
- `CREATE`
- `REPLACE`
- `GRANT`
- `REVOKE`
- les requêtes multiples séparées par plusieurs instructions.

Si une requête valide n'a pas de `LIMIT`, l'application ajoute `LIMIT 100`.

## 7. Comment vérifier que Gemini est réellement utilisé

Dans l'interface Streamlit, après une question en mode `llm`, vérifier :

- `source_reelle = gemini_api`
- `fallback_utilise = non`
- `interpretation_source = gemini_api`

Si `source_reelle = rules_fallback`, cela signifie que Gemini a échoué ou n'était pas disponible, puis que l'application a utilisé le mode `rules` comme mesure de robustesse.

Pour forcer une vérification sans fallback :

```bash
export SQL_GENERATION_MODE=llm
export DISABLE_LLM_FALLBACK=true
python scripts/verify_gemini_real.py
```

Résultat attendu si Gemini fonctionne :

- le script confirme que `GEMINI_API_KEY` est définie sans afficher sa valeur ;
- le modèle Gemini est affiché ;
- `source_reelle: gemini_api` apparaît ;
- un SQL retourné par Gemini est affiché.

Pour vérifier le comportement d'erreur :

```bash
export SQL_GENERATION_MODE=llm
export DISABLE_LLM_FALLBACK=true
export GEMINI_API_KEY=fake_key
python scripts/verify_gemini_real.py
```

Résultat attendu : le script échoue clairement avec une erreur Gemini, sans basculer vers `rules`.

## 8. Comprendre le fallback

- `fallback_utilise = non` : la source réelle a répondu directement.
- `fallback_utilise = oui` : Gemini a échoué et l'application a utilisé `rules`.
- `DISABLE_LLM_FALLBACK=true` : le fallback SQL est désactivé pour prouver l'appel Gemini réel.
- `DISABLE_LLM_INTERPRETATION_FALLBACK=true` : le fallback d'interprétation locale est désactivé.

## 9. Commandes de validation avant remise

```bash
python3 -m py_compile app/app.py app/src/*.py
python3 -m unittest discover -s tests -p "test_*.py" -v
git status --short
git check-ignore -v .env
grep -R "GEMINI_API_KEY=" . --exclude=".env" --exclude-dir=".git"
docker compose config
```

## 10. Limites à mentionner

- Le mode Gemini nécessite une clé API et un accès réseau.
- Gemini peut produire du JSON invalide ou un SQL incorrect.
- La validation SQL reste obligatoire.
- La visualisation automatique est simple.
- Le prototype couvre un jeu de données limité de ventes.
