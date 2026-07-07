Guide de démonstration et validation
===================================

Ce document présente les points importants pour la démonstration de l'application et la validation des requêtes SQL.

Modes de génération SQL
- `rules` : génération par règles locales (méthode de secours fiable).
- `llm` : génération via l'API Gemini (LLM). Peut basculer en mode strict sans fallback en définissant `DISABLE_LLM_FALLBACK=true`.

Validation SQL (règles principales)
- Les requêtes autorisées commencent par `SELECT` ou `WITH` (CTE). Les requêtes `WITH` doivent contenir une instruction `SELECT` finale.
- Les requêtes contenant des mots-clés dangereux sont rejetées : `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `TRUNCATE`, `GRANT`, `REVOKE`, `EXEC`, `CALL`, `MERGE`.
- Les requêtes multi-instructions (plus d'un `;`) sont rejetées.
- Les blocs Markdown/```sql``` sont nettoyés automatiquement avant validation.
- Si la requête finale n'a pas de `LIMIT`, le validateur ajoute `LIMIT 100;` pour éviter des retours trop volumineux.

Interprétation des résultats
- Si `SQL_INTERPRETATION_MODE=llm`, l'application tente d'interpréter les résultats via Gemini et affiche une interprétation structurée (`interpretation`, `key_findings`, `business_comment`, `limitations`, `confidence`).
- Si Gemini échoue, l'application retombe sur un interpréteur local déterministe sauf si `DISABLE_LLM_INTERPRETATION_FALLBACK=true`.

Recommandations pour la démo
- Pour montrer la génération LLM réelle, fournir une clé valide `GEMINI_API_KEY` en variable d'environnement (ne pas l'insérer dans les logs ni dans le code).
- Pour démontrer la sécurité SQL, tester :
  - une requête `WITH ... SELECT` (CTE) sans `LIMIT` et vérifier que `LIMIT 100;` est ajouté et que la requête s'exécute.
  - une injection ou requête `DROP TABLE` et vérifier le rejet avec message d'erreur.

Commandes utiles
```bash
# Lancer les tests unitaires
python3 -m unittest discover -s tests -p "test_*.py" -v

# Lancer l'application localement (Docker)
docker compose up --build
```


# Guide de démonstration — Agent Data Analyst

## 1. Lancement du projet

1. Vérifier que le fichier `.env` contient les bonnes variables PostgreSQL.
2. Dans le dossier racine du projet :

```bash
docker compose up --build
```

3. Ouvrir le navigateur à l'adresse :

```text
http://localhost:8501
```

## 2. Questions à tester pendant la démonstration

- "Quels sont les 5 produits les plus vendus ?"
- "Quel est le chiffre d'affaires par mois ?"
- "Quel est le chiffre d'affaires par client ?"
- "Quel est le chiffre d'affaires par pays ?"
- Question non comprise à tester : "Quelle est la météo aujourd'hui ?"

## 3. Sections de l'interface

### Question utilisateur

Permet à l'utilisateur de saisir une question en langage naturel ou de charger une question prédéfinie depuis la barre latérale.

### Mode de génération SQL utilisé

Affiche le mode actif : `rules` ou `llm`.
- `rules` : génération SQL basée sur des règles statiques.
- `llm` : utilisation de la Gemini API pour générer la requête SQL.

### Requête SQL générée

Affiche la requête SQL construite dans un bloc lisible.

### Statut de validation

Indique si la requête SQL est valide ou non :
- succès si la requête est acceptée.
- erreur si la requête est refusée ou si la question n'est pas comprise.

### Explication de la requête SQL

Affiche une explication simple en français de la requête générée. Cela aide l'utilisateur non technique à comprendre :
- si la requête sélectionne des données,
- si elle filtre des lignes avec `WHERE`,
- si elle regroupe les résultats avec `GROUP BY`,
- si elle trie avec `ORDER BY`,
- si elle limite les résultats avec `LIMIT`,
- et si elle calcule des totaux, des comptes ou des moyennes.

### Résultats tabulaires

Affiche les résultats de la requête sous forme de tableau si la requête est valide.

### Interprétation analytique

Donne une lecture automatique des résultats, notamment :
- nombre de lignes retournées,
- nombre de colonnes,
- valeur maximale d'une colonne numérique.
- en mode `llm`, l’interprétation peut être générée par Gemini pour un style plus métier et plus naturel.

### Visualisation

Affiche un graphique simple si le résultat contient au moins une colonne texte et une colonne numérique.

### Historique de session

Affiche les dernières questions posées, la requête générée et le statut de validation pour chaque question.

## 4. Limites actuelles à mentionner

- Le prototype n'autorise que des requêtes `SELECT`.
- Le mode `llm` utilise la Gemini API pour générer les requêtes, mais il reste limité à des questions simples.
- La validation finale passe toujours par `sql_validator.py` avant exécution.
- Si Gemini ne répond pas ou renvoie une requête invalide, le système retombe sur le mode `rules`.
- Le moteur d'interprétation reste basique et ne fournit pas de rapport métier avancé.
- Le système ne gère pas encore des questions SQL complexes ou des requêtes multi-table très spécifiques.

## 5. Configurer le mode LLM avec Gemini

1. Créez une clé Gemini API dans la console Google Cloud ou Gemini.
2. Dans `.env`, ajoutez ou mettez à jour :

```text
GEMINI_MODEL=gemini-2.5-flash-lite
GEMINI_API_KEY=votre_cle_api_gemini
SQL_GENERATION_MODE=llm
```

Le mode `llm` utilise uniquement Gemini. Il n'y a pas d'autre provider supporté dans le projet.

3. Redémarrez le projet :

```bash
docker compose down
docker compose up --build
```

4. Comment tester le mode LLM :
- Posez une question analytique telle que "Quel est le chiffre d'affaires par mois ?"
- Vérifiez que la section "Explication de la requête SQL" décrit l'opération.
- Vérifiez que la requête SQL générée est affichée dans l'interface.

5. Que faire si Gemini ne répond pas :
- Vérifiez la valeur de `GEMINI_API_KEY` dans `.env`.
- Si l'appel échoue, le système retombe automatiquement sur le mode `rules`.
- Vérifiez la connectivité HTTPS sortante vers `generativelanguage.googleapis.com`.
- Si nécessaire, passez temporairement en mode `rules` avec :

```text
SQL_GENERATION_MODE=rules
```

6. Rappel important :
- La requête générée par Gemini n'est jamais exécutée directement.
- Elle passe toujours par la validation SQL de `sql_validator.py` avant exécution.

## 6. Validation réelle du mode Gemini

Pour prouver que le mode `llm` appelle réellement Gemini et ne retombe pas silencieusement sur `rules` :

1. Assurez-vous que `SQL_GENERATION_MODE=llm` dans votre `.env`.
2. Activez le mode strict de diagnostic :

```bash
export DISABLE_LLM_FALLBACK=true
```

3. Lancez le script de vérification :

```bash
python scripts/verify_gemini_real.py
```

4. Interprétez les résultats :
- si Gemini fonctionne, le script affiche `source_reelle: gemini_api` et le SQL retourné.
- si Gemini échoue, le script termine avec une erreur claire.

5. Tester avec une fausse clé :
- définissez `GEMINI_API_KEY=fake_key`.
- relancez `python scripts/verify_gemini_real.py`.
- attendez une erreur explicite indiquant l’échec de Gemini.

6. Comment lire `fallback_utilise` :
- en mode normal, si l’appel Gemini échoue et que `DISABLE_LLM_FALLBACK` n'est pas activé, l'UI peut afficher `fallback_utilise: oui`.
- si `DISABLE_LLM_FALLBACK=true`, alors l’erreur est propagée et aucune requête rules n’est utilisée.
