FORBIDDEN_KEYWORDS = [
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE",
    "GRANT", "REVOKE", "EXEC", "CALL", "MERGE"
]


def validate_sql(sql: str) -> tuple[bool, str]:
    """Valide une requete SQL avant execution.

    Le prototype accepte uniquement les requetes SELECT.
    """
    if not sql or not sql.strip():
        return False, "La requete SQL est vide."

    normalized = sql.strip().upper()

    if not normalized.startswith("SELECT"):
        return False, "Seules les requetes SELECT sont autorisees."

    for keyword in FORBIDDEN_KEYWORDS:
        if keyword in normalized:
            return False, f"Mot-cle interdit detecte : {keyword}"

    if ";" in sql.strip().rstrip(";"):
        return False, "Une seule requete SQL est autorisee a la fois."

    return True, "Requete valide."


def add_limit_if_missing(sql: str, limit: int = 100) -> str:
    normalized = sql.upper()
    if " LIMIT " not in normalized:
        return sql.rstrip("; ") + f" LIMIT {limit};"
    return sql.rstrip("; ") + ";"
