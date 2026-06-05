import os
from sqlalchemy import create_engine


def get_database_url() -> str:
    host = os.getenv("DB_HOST", "db")
    port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "sales_db")
    user = os.getenv("DB_USER", "stage_user")
    password = os.getenv("DB_PASSWORD", "stage_password")
    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db_name}"


def get_engine():
    return create_engine(get_database_url())
