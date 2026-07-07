# Rapport de projet — Agent Data Analyst

## 1. Présentation générale

Ce projet est un prototype d'agent d'analyse décisionnelle universitaire construit avec Streamlit et PostgreSQL. Il permet à l'utilisateur de poser des questions en langage naturel sur des données de ventes et de générer automatiquement des requêtes SQL pour analyser ces données.

## 2. Objectifs du prototype

- Fournir une interface web simple pour interroger des données.
- Transformer une question en langage naturel en requête SQL.
- Assurer une protection minimale contre les requêtes SQL dangereuses.
- Exécuter les requêtes sur une base de données PostgreSQL locale.
- Présenter les résultats sous forme de tableau et de graphique.
- Préparer une architecture flexible pour l’intégration future d’un LLM.

## 3. Architecture du projet

### 3.1. Composants principaux

- `app/app.py`
  - Application Streamlit.
  - Affiche le formulaire de question et une barre latérale.
  - Propose des questions analytiques prédéfinies.
  - Conserve l'historique des questions de la session.
  - Ordonne le flux : génération SQL, validation, exécution, interprétation, visualisation.

- `app/src/sql_generator.py`
  - Point d'entrée unique pour la génération SQL.
  - Lit la variable d'environnement `SQL_GENERATION_MODE`.
  - Mode `rules` : génération statique par règles.
  - Mode `llm` : appel fonctionnel au module `llm_sql_generator.py`.
  - Fallback automatique vers le mode `rules` en cas d'échec du mode LLM.

- `app/src/llm_sql_generator.py`
  - Nouvelle couche pour l'intégration Gemini API.
  - Fournit `generate_sql_with_llm(question, schema_context)`.
  - Appelle uniquement l'endpoint Gemini et parse une réponse JSON stricte.

- `app/src/sql_validator.py`
  - Valide la requête SQL avant exécution.
  - Autorise uniquement les requêtes commençant par `SELECT`.
  - Bloque les mots-clés dangereux (`INSERT`, `UPDATE`, `DELETE`, `DROP`, etc.).
  - Empêche plusieurs requêtes dans un seul envoi.
  - Ajoute une clause `LIMIT` si elle manque.

- `app/src/query_executor.py`
  - Exécute la requête validée via SQLAlchemy.
  - Retourne un `pandas.DataFrame`.

- `app/src/result_interpreter.py`
  - Analyse basique du résultat.
  - Informe sur le nombre de lignes et colonnes.
  - Donne une observation simple sur la colonne numérique la plus élevée.
- `app/src/sql_explainer.py`
  - Nouveau module d’explication SQL.
  - Fournit une description simple en français de la requête générée.
  - Prend en charge les cas `SUM`, `COUNT`, `AVG`, `MIN`, `MAX`, `GROUP BY`, `ORDER BY`, `LIMIT`, `JOIN`, `WHERE`.
- `app/src/llm_sql_generator.py`
  - Intégration prête pour Gemini API en ligne.
  - Utilise `urllib.request` et la variable `GEMINI_API_KEY`.
  - Génère une réponse JSON stricte contenant `sql`, `explanation` et `confidence`.
  - Fallback automatique vers le mode `rules` en cas d'absence de clé API, d'erreur Gemini ou de JSON invalide.
- `app/src/llm_result_interpreter.py`
  - Nouveau module d'interprétation LLM des résultats.
  - En mode `llm`, appelle Gemini pour produire une interprétation analytique métier à partir du DataFrame retourné.
  - Limite le prompt à 20 lignes maximum, n'envoie que des colonnes, types, aperçu et statistiques numériques.
  - Fallback vers l’interpréteur local existant si Gemini échoue, sauf si `DISABLE_LLM_INTERPRETATION_FALLBACK=true`.

- `app/src/db_connection.py`
  - Crée le moteur SQLAlchemy avec les paramètres PostgreSQL.
  - Lit les variables d'environnement de connexion.

### 3.2. Flux global

1. L'utilisateur saisit une question ou charge une question prédéfinie.
2. `sql_generator.py` génère une requête SQL selon le mode configuré.
3. `sql_validator.py` vérifie la requête et ajoute un `LIMIT` si nécessaire.
4. `query_executor.py` exécute la requête dans PostgreSQL.
5. Les résultats sont affichés dans Streamlit.
6. `result_interpreter.py` ajoute une interprétation textuelle.
7. Si possible, une visualisation Plotly est affichée.

## 4. Infrastructure Docker

### 4.1. `Dockerfile`

- Base : `python:3.11-slim`
- copie de `app/requirements.txt`
- installation des dépendances Python
- copie de l'application `app/`
- exposition du port `8501`
- exécution de Streamlit sur `0.0.0.0:8501`

### 4.2. `docker-compose.yml`

Services :

- `app`
  - construit l'image à partir du `Dockerfile`
  - expose `8501:8501`
  - monte `app`, `docs`, `tests`
  - dépend de `db`

- `db`
  - image `postgres:16`
  - expose `5432:5432`
  - initialise la base via `database/init.sql`
  - healthcheck PostgreSQL

### 4.3. Variables d'environnement

Fichier d'exemple : `.env.example`

- `POSTGRES_DB=sales_db`
- `POSTGRES_USER=stage_user`
- `POSTGRES_PASSWORD=stage_password`
- `DB_HOST=db`
- `DB_PORT=5432`
- `DB_NAME=sales_db`
- `DB_USER=stage_user`
- `DB_PASSWORD=stage_password`

Le fichier `.env` présent est cohérent avec cette configuration.

## 5. Base de données et données de test

### 5.1. Schéma

`database/init.sql` crée cinq tables :

- `categories`
- `customers`
- `products`
- `orders`
- `order_items`

Les clés étrangères sont :

- `orders.customer_id` → `customers.customer_id`
- `order_items.order_id` → `orders.order_id`
- `order_items.product_id` → `products.product_id`
- `products.category_id` → `categories.category_id`

### 5.2. Données présentes

- Catégories : Ordinateurs, Accessoires, Logiciels, Services.
- Clients : Alpha Inc., Nordik SARL, Caribe Trading, TechVision, DataPlus.
- Produits : plusieurs références avec prix unitaires.
- Commandes et lignes de commandes pour simuler des ventes.

## 6. Documentation de support

- `docs/questions_tests.md` : listes des questions de test, intentions analytiques, requêtes attendues et résultats attendus.
- `docs/schema_context.md` : description des tables, colonnes et relations pour guider une future intégration LLM.

Ces documents sont cohérents avec le schéma de `database/init.sql`.

## 7. Dépendances

Dépendances Python actuelles :

- `streamlit==1.41.1`
- `pandas==2.2.3`
- `SQLAlchemy==2.0.36`
- `psycopg2-binary==2.9.10`
- `plotly==5.24.1`
- `python-dotenv==1.0.1`

## 8. Mode d'emploi

### 8.1. Lancer le prototype

```bash
docker compose up --build
```

Puis ouvrir `http://localhost:8501`.

### 8.2. Arrêter le prototype

```bash
docker compose down
```

### 8.3. Réinitialiser la base de données

```bash
docker compose down -v
docker compose up --build
```

### 8.4. Mode de génération SQL

La variable d'environnement `SQL_GENERATION_MODE` contrôle le comportement :

- `rules` : mode par défaut, génération par règles statiques.
- `llm` : tentative de génération via `app/src/llm_sql_generator.py`.

En mode `llm`, si la génération échoue ou est non reconnue, le flux retombe sur le mode `rules`.

## 9. Points forts

- Application Streamlit simple et fonctionnelle.
- Système de questions pré-définies et d'historique de session.
- Validation SQL sûre pour limiter les exécutions dangereuses.
- Architecture LLM optionnelle implémentée sans dépendance externe.
- Comportement résilient avec fallback vers les règles.
- Base PostgreSQL initialisée automatiquement via Docker.
- Tests unitaires simples pour le générateur et le validateur.

## 10. Tests et validation

Tests ajoutés dans `tests/test_sql_components.py` :

- génération SQL en mode `rules`
- génération SQL en mode `llm`
- fallback LLM vers `rules` en cas d'erreur
- validation SQL refuse les requêtes non-SELECT
- ajout automatique de `LIMIT` lorsque nécessaire

Découverte et exécution des tests :

- `python3 -m unittest discover -s tests -p "test_*.py" -v`
- 22 tests découverts
- 22 tests réussis
- 0 tests échoués
- 0 erreurs

Compilations Python exécutées :

```bash
python3 -m py_compile app/app.py app/src/sql_generator.py app/src/llm_sql_generator.py app/src/sql_explainer.py app/src/sql_validator.py app/src/result_interpreter.py app/src/query_executor.py
```

Commandes Docker validées :

- `SQL_GENERATION_MODE=rules docker compose up --build`
  - image construite
  - services `db` et `app` démarrés
  - `db` healthy
  - `app` accessible sur `http://0.0.0.0:8501`

- `SQL_GENERATION_MODE=llm GEMINI_API_KEY= docker compose up --build`
  - image construite
  - services démarrés
  - fallback LLM vers rules couvert
  - `app` accessible sur `http://0.0.0.0:8501`

- `docker compose up --build`
  - clé Gemini détectée dans `.env`
  - image construite
  - services démarrés
  - `app` accessible sur `http://0.0.0.0:8501`

## 11. Modifications récentes

- `app/app.py` : questions prédéfinies, historique de session, messages d'erreur améliorés.
- `app/src/sql_generator.py` : mode `rules` / `llm`, fallback automatique.
- `app/src/llm_sql_generator.py` : intégration Gemini API via urllib, sans simulateur.
- `app/src/result_interpreter.py` : interprétation francophone des résultats de DataFrame.
- `app/src/sql_explainer.py` : explication en français des requêtes SQL générées.
- `app/src/query_executor.py`, `app/src/db_connection.py` : import standardisé et exécution SQL.
- `docs/schema_context.md` : contexte schéma pour LLM.
- `docs/questions_tests.md` : plan de tests de questions SQL.
- `tests/test_sql_components.py` : tests unitaires de base.
- `tests/test_llm_sql_generator.py` : tests unitaires Gemini JSON valide, invalide et gestion d'absence de clé.
- `tests/test_result_interpreter.py` : tests unitaires d’interprétation de données.
- `tests/test_sql_explainer.py` : tests unitaires d’explication SQL.

## 12. Limitations et pistes d'évolution

- L'intégration LLM reste préparatoire et n'utilise pas de vraie API.
- Le générateur actuel couvre un ensemble limité de questions.
- L'interprétation des résultats reste simpliste.
- Il est recommandé d'ajouter du parsing SQL et des tests d'intégration.

## 13. Conclusion

La version actuelle est stabilisée et cohérente. Le projet garde une architecture simple tout en étant prêt pour une future évolution vers un générateur SQL plus intelligent.
