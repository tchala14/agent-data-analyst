import re
from typing import Optional, Tuple


FORBIDDEN_KEYWORDS = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "TRUNCATE",
    "GRANT",
    "REVOKE",
    "EXEC",
    "CALL",
    "MERGE",
]


def _strip_markdown(sql: str) -> str:
    # Remove ```sql fences and plain ``` fences
    if not sql:
        return sql
    s = sql.strip()
    # remove leading ```sql or ``` and trailing ```
    s = re.sub(r"^```\s*sql\s*", "", s, flags=re.I)
    s = re.sub(r"^```\s*", "", s, flags=re.I)
    s = re.sub(r"```\s*$", "", s)
    return s.strip()


def _has_forbidden_keyword(sql: str) -> Tuple[bool, Optional[str]]:
    for kw in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{re.escape(kw)}\b", sql, flags=re.I):
            return True, kw
    return False, None


def validate_sql(sql: str) -> tuple[bool, str]:
    """Valide une requete SQL avant execution.

    Accepts:
    - SELECT ...
    - WITH ... SELECT ...

    Rejects any SQL containing forbidden keywords, multiple statements, or missing final SELECT.
    """
    if not sql or not str(sql).strip():
        return False, "La requete SQL est vide."

    cleaned = _strip_markdown(str(sql))
    # Reject multiple statements separated by semicolons (except an optional trailing one)
    parts = [p for p in (part.strip() for part in cleaned.split(";")) if p]
    if len(parts) > 1:
        return False, "Une seule requete SQL est autorisee a la fois."

    single = parts[0] if parts else ""
    if not single:
        return False, "La requete SQL est vide."

    # Determine first token
    m = re.match(r"^\s*(\w+)", single, flags=re.I)
    first = m.group(1).lower() if m else ""

    # If the query does NOT start with SELECT or WITH, keep legacy rejection message
    if first not in ("select", "with"):
        return False, "Seules les requetes SELECT sont autorisees."

    # Forbidden keywords anywhere (only relevant now for SELECT or WITH queries)
    has_forbidden, found_kw = _has_forbidden_keyword(cleaned)
    if has_forbidden:
        return False, f"Mot-cle interdit detecte : {found_kw}"

    if first == "select":
        # simple select - ok
        return True, "Requete valide."

    if first == "with":
        # ensure there is a final SELECT in the query
        selects = list(re.finditer(r"\bselect\b", cleaned, flags=re.I))
        if not selects:
            return False, "Requete WITH invalide : aucune instruction SELECT finale trouvee."
        # OK if no forbidden keywords (checked above)
        return True, "Requete valide."

    # Fallback (shouldn't be reached)
    return False, "Seules les requetes SELECT sont autorisees."


def add_limit_if_missing(sql: str, limit: int = 100) -> str:
    s = _strip_markdown(str(sql))
    # Remove trailing semicolons and whitespace for processing
    s = s.rstrip().rstrip(";")

    # Find position of the last SELECT to inspect the final select statement
    matches = list(re.finditer(r"\bselect\b", s, flags=re.I))
    if matches:
        last_select_pos = matches[-1].start()
        final_stmt = s[last_select_pos:]
    else:
        final_stmt = s

    if re.search(r"\blimit\b", final_stmt, flags=re.I):
        return s + ";"

    # append limit to the whole SQL (puts it on the final select)
    return s + f" LIMIT {limit};"
