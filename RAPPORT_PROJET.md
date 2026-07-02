# Rapport de projet — Agent Data Analyst

## 1. Présentation générale

Ce projet est un prototype d'agent d'analyse décisionnelle basé sur Streamlit et PostgreSQL. Il permet à un utilisateur de poser une question en langage naturel, de générer une requête SQL, de l'exécuter sur une base de données de ventes, puis d'afficher les résultats et une interprétation simple.

## 2. Objectifs du prototype

- Démontrer une interface utilisateur simple pour l'analyse de données.
- Générer automatiquement des requêtes SQL à partir de questions en langage naturel.
- Assurer une validation de sécurité pour éviter l'exécution de requêtes dangereuses.
- Exécuter les requêtes dans une base PostgreSQL et présenter les résultats.
- Afficher une visualisation automatique si possible.

## 3. Architecture et flux d'exécution

### 3.1. Composants principaux

- `app/app.py`
  - Interface Streamlit.
  - Collecte la question de l'utilisateur.
  - Appelle la génération SQL, la validation, l'exécution et l'interprétation.
  - Affiche les résultats et génère une visualisation avec Plotly.

- `app/src/sql_generator.py`
  - Génération de requêtes SQL depuis la question.
  - Prototype non basé sur un LLM, adapté à des questions ciblées.

- `app/src/sql_validator.py`
  - Vérifie que la requête SQL commence par `SELECT`.
  - Bloque les mots-clés dangereux (`INSERT`, `UPDATE`, `DELETE`, `DROP`, etc.).
  - Ajoute une clause `LIMIT` si elle manque.

- `app/src/query_executor.py`
  - Exécute la requête SQL avec SQLAlchemy.
  - Retourne un `pandas.DataFrame`.

- `app/src/result_interpreter.py`
  - Produit une interprétation sommaire des résultats.
  - Indique le nombre de lignes/colonnes et la valeur maximale d'une colonne numérique.

- `app/src/db_connection.py`
  - Crée et configure le moteur SQLAlchemy.
  - Lit les informations de connexion depuis les variables d'environnement.

### 3.2. Flux global

1. L'utilisateur saisit une question dans Streamlit.
2. Le module `sql_generator.py` produit une requête SQL.
3. Le module `sql_validator.py` valide la requête et ajoute un `LIMIT` si nécessaire.
4. Le module `query_executor.py` exécute la requête dans PostgreSQL.
5. Les résultats sont affichés dans l'interface.
6. Le module `result_interpreter.py` génère un résumé simple.
7. Une visualisation automatique est affichée si la table contient au moins une colonne texte et une colonne numérique.

## 4. Infrastructure Docker

### 4.1. `Dockerfile`

- Base : `python:3.11-slim`
- Installation des dépendances listées dans `app/requirements.txt`
- Copie de l'application dans `/app`
- Exposition du port `8501`
- Lancement de Streamlit sur `0.0.0.0:8501`

### 4.2. `docker-compose.yml`

Services définis :

- `app`
  - Construction depuis le `Dockerfile`.
  - Porte exposée : `8501:8501`.
  - Dépend de `db`.

- `db`
  - Image `postgres:16`.
  - Expose `5432:5432`.
  - Initialise la base avec `database/init.sql`.
  - Healthcheck PostgreSQL configuré.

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

## 5. Base de données

### 5.1. Schéma

Le script `database/init.sql` crée les tables suivantes :

- `categories`
- `customers`
- `products`
- `orders`
- `order_items`

### 5.2. Données de test

- Catégories : Ordinateurs, Accessoires, Logiciels, Services.
- Clients : Plusieurs clients de Canada, France et Haïti.
- Produits : Gamme de hardware, accessoires et services.
- Commandes et lignes de commande pour simuler des ventes.

## 6. Dépendances

Liste des dépendances Python :

- `streamlit==1.41.1`
- `pandas==2.2.3`
- `SQLAlchemy==2.0.36`
- `psycopg2-binary==2.9.10`
- `plotly==5.24.1`
- `python-dotenv==1.0.1`

## 7. Mode d'emploi

### 7.1. Lancer le prototype

```bash
docker compose up --build
```

Puis ouvrir : `http://localhost:8501`

### 7.2. Arrêter le prototype

```bash
docker compose down
```

### 7.3. Réinitialiser la base de données

```bash
docker compose down -v
docker compose up --build
```

## 8. Points forts

- Prototype léger et facilement déployable.
- Séparation claire entre génération SQL, validation, exécution et interprétation.
- Base de données de test auto-initialisée.
- Visualisation automatique avec Plotly.

## 9. Limitations et améliorations possibles

### 9.1. Limitations actuelles

- Le générateur SQL est basé sur des règles statiques et couvre un sous-ensemble de requêtes.
- Le validateur autorise uniquement `SELECT` et effectue un filtrage basique.
- L'interprétation des résultats est minimale.
- Aucune gestion avancée des erreurs métier ou des requêtes complexes.

### 9.2. Recommandations d'amélioration

- Intégrer un vrai modèle de génération de requêtes SQL (LLM ou moteur dédié).
- Ajouter une gestion des sessions et des historiques de requêtes.
- Améliorer la validation SQL avec un parseur SQL plus robuste.
- Enrichir l'interface utilisateur avec des filtres, des templates de questions, et des tableaux de bord.
- Ajouter des tests unitaires et des tests d'intégration.

## 10. Conclusion

Ce projet est un bon prototype de démonstration pour un assistant d'analyse de données. Il combine une application web simple, une base PostgreSQL initialisée automatiquement et un pipeline de transformation question → SQL → résultats. Avec quelques évolutions, il peut devenir un outil utile pour l'exploration de données et la génération de rapports.
