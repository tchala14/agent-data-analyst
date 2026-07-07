# Rapport de projet — Agent Data Analyst

## 1. Présentation générale

Agent Data Analyst est un prototype universitaire d'analyse décisionnelle construit avec Streamlit, PostgreSQL et Docker. L'utilisateur pose une question en langage naturel sur des données de ventes, puis l'application génère une requête SQL, la valide, l'exécute sur PostgreSQL, affiche les résultats, produit une interprétation analytique et propose une visualisation simple.

Le projet supporte deux modes de génération SQL :

- `rules` : génération locale déterministe par règles.
- `llm` : génération via Gemini API.

Le mode `rules` reste disponible et sert aussi de fallback de robustesse lorsque Gemini est indisponible ou retourne une réponse inexploitable.

## 2. Objectifs du prototype

- Fournir une interface web simple pour interroger des données de ventes.
- Transformer une question en langage naturel en requête SQL.
- Utiliser Gemini API en mode `llm` pour générer les requêtes SQL.
- Utiliser Gemini API en mode `llm` pour interpréter les résultats analytiques.
- Conserver un mode `rules` fiable et démontrable sans dépendance externe.
- Valider les requêtes SQL avant exécution.
- Exécuter uniquement des requêtes de lecture contrôlées sur PostgreSQL.
- Présenter les résultats sous forme de tableau, interprétation et graphique.

## 3. Architecture du projet

### 3.1. Composants principaux

- `app/app.py`
  - Application Streamlit.
  - Affiche la question utilisateur, les modes, les métadonnées, le SQL, la validation, les résultats, l'interprétation et la visualisation.
  - Conserve l'historique de session.
  - Orchestre le flux complet de l'application.

- `app/src/sql_generator.py`
  - Point d'entrée de génération SQL.
  - Lit `SQL_GENERATION_MODE`.
  - Utilise le mode `rules` ou le mode `llm`.
  - Gère le fallback vers `rules` lorsque Gemini échoue, sauf si `DISABLE_LLM_FALLBACK=true`.

- `app/src/llm_sql_generator.py`
  - Intégration Gemini API pour la génération SQL.
  - Appelle l'endpoint `generateContent`.
  - Demande une réponse JSON stricte contenant `sql`, `explanation` et `confidence`.
  - Ne contient pas de simulateur ni de mapping statique caché.

- `app/src/sql_validator.py`
  - Autorise `SELECT` et `WITH ... SELECT`.
  - Bloque les mots-clés dangereux.
  - Refuse les requêtes multiples.
  - Ajoute `LIMIT` si nécessaire.

- `app/src/query_executor.py`
  - Exécute la requête validée via SQLAlchemy.
  - Retourne un `pandas.DataFrame`.

- `app/src/result_interpreter.py`
  - Produit une interprétation locale déterministe du DataFrame.

- `app/src/llm_result_interpreter.py`
  - Utilise Gemini API pour produire une interprétation analytique en français.
  - Envoie un aperçu limité du DataFrame, avec colonnes, types et statistiques numériques.
  - Bascule vers l'interpréteur local si Gemini échoue, sauf si `DISABLE_LLM_INTERPRETATION_FALLBACK=true`.

- `app/src/sql_explainer.py`
  - Explique la requête SQL en français.

- `app/src/db_connection.py`
  - Construit l'URL PostgreSQL à partir des variables d'environnement.

## 4. Flux global

1. L'utilisateur saisit une question dans Streamlit.
2. `sql_generator.py` génère une requête en mode `rules` ou `llm`.
3. En mode `llm`, Gemini API est appelé.
4. Si Gemini échoue et que le fallback est autorisé, le mode `rules` prend le relais.
5. `sql_validator.py` valide la requête.
6. `add_limit_if_missing` limite le volume de résultats.
7. `query_executor.py` exécute la requête dans PostgreSQL.
8. Les résultats sont affichés dans Streamlit.
9. `sql_explainer.py` explique la requête.
10. `result_interpreter.py` ou `llm_result_interpreter.py` interprète les résultats.
11. Une visualisation Plotly est générée lorsque les colonnes le permettent.

## 5. Docker et environnement

Le projet utilise :

- `Dockerfile` pour construire l'application Streamlit.
- `docker-compose.yml` pour lancer `app` et `db`.
- PostgreSQL 16 pour la base de données.
- `database/init.sql` pour initialiser le schéma et les données.
- `.env.example` comme modèle de configuration.

Le fichier `.env` doit rester local et ne doit jamais être versionné.

## 6. Variables importantes

- `SQL_GENERATION_MODE=rules|llm`
- `GEMINI_API_KEY=`
- `GEMINI_MODEL=gemini-2.5-flash-lite`
- `DISABLE_LLM_FALLBACK=false`
- `DISABLE_LLM_INTERPRETATION_FALLBACK=false`
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`

`DISABLE_LLM_FALLBACK=true` permet de vérifier que Gemini est réellement utilisé, car l'application échoue clairement au lieu de retomber silencieusement sur `rules`.

## 7. Tests et validation

Commande de test :

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

État actuel :

- Tests exécutés : 51
- Statut : OK
- Les tests couvrent la génération `rules`, Gemini mocké, fallback, mode strict, absence de clé, JSON invalide, validation SQL, CTE `WITH ... SELECT`, interprétation locale, interprétation LLM et explication SQL.

## 8. Points forts

- Flux complet fonctionnel de la question au résultat.
- Deux modes de génération SQL.
- Gemini API réellement intégrée.
- Fallback rules clair et contrôlé.
- Validation SQL obligatoire avant exécution.
- Tests unitaires nombreux et rapides.
- Docker Compose simple pour la démonstration.
- Documentation de démonstration présente.

## 9. Limitations réelles

- Le mode `llm` dépend de Gemini API.
- Une clé API valide est nécessaire pour démontrer Gemini en conditions réelles.
- Gemini peut retourner du JSON invalide ou incomplet.
- Gemini peut produire une requête SQL incorrecte ou utilisant des colonnes inexistantes.
- La validation SQL reste indispensable avant exécution.
- Le validateur est basé sur des règles et regex, pas sur un parser SQL complet.
- La visualisation automatique reste simple et dépend des types de colonnes retournés.
- L'interprétation locale est volontairement synthétique.
- L'interprétation LLM ne doit être considérée que comme une aide analytique.

## 10. Commandes de remise recommandées

```bash
python3 -m py_compile app/app.py app/src/*.py
python3 -m unittest discover -s tests -p "test_*.py" -v
git status --short
git check-ignore -v .env
docker compose config
docker compose up --build
```

Pour réinitialiser la base :

```bash
docker compose down -v
docker compose up --build
```

## 11. Conclusion

Le projet est prêt pour une remise universitaire après validation manuelle finale de la démonstration Docker et, si possible, d'un appel Gemini réel. L'architecture reste volontairement simple, mais couvre le cycle complet : question utilisateur, génération SQL, validation, exécution PostgreSQL, résultats, interprétation et visualisation.
