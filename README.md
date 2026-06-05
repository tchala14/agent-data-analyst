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
