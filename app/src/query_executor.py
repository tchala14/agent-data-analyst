import pandas as pd
from sqlalchemy import text
from src.db_connection import get_engine


def execute_query(sql: str) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as connection:
        return pd.read_sql(text(sql), connection)
