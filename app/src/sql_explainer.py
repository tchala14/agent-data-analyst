import re


def _clean_sql(sql: str) -> str:
    return re.sub(r"\s+", " ", sql.strip(), flags=re.MULTILINE | re.IGNORECASE)


def _contains(pattern: str, sql: str) -> bool:
    return re.search(pattern, sql, flags=re.IGNORECASE) is not None


def _extract_function_arguments(func_name: str, sql: str) -> str:
    match = re.search(rf"{func_name}\s*\(([^)]*)\)", sql, flags=re.IGNORECASE)
    return match.group(1).strip() if match else ""


def explain_sql(sql: str) -> str:
    if not sql or not isinstance(sql, str):
        return "La requête SQL est vide ou invalide."

    normalized = _clean_sql(sql)
    lower = normalized.lower()

    if not _contains(r"^select\s", lower):
        return "La requête SQL ne semble pas être une instruction SELECT valide."

    parts = ["Cette requête sélectionne des données"]

    if _contains(r"join\s", lower):
        parts.append("et combine plusieurs tables avec une jointure")

    if _contains(r"where\s", lower):
        parts.append("en filtrant les lignes selon des conditions")

    summary = []

    if _contains(r"sum\s*\(", lower):
        expr = _extract_function_arguments("sum", normalized)
        if "unit_price" in expr.lower() and "quantity" in expr.lower():
            summary.append(
                "Elle calcule un total à partir des quantités et des prix unitaires"
            )
        else:
            summary.append("Elle calcule un total à partir des valeurs sélectionnées")

    if _contains(r"count\s*\(", lower):
        summary.append("Elle compte le nombre d'éléments ou de lignes retournés")

    if _contains(r"avg\s*\(", lower):
        summary.append("Elle calcule une moyenne sur la colonne choisie")

    if _contains(r"min\s*\(", lower):
        summary.append("Elle recherche la valeur minimale dans la sélection")

    if _contains(r"max\s*\(", lower):
        summary.append("Elle recherche la valeur maximale dans la sélection")

    if _contains(r"group by\s", lower):
        summary.append(
            "Les résultats sont regroupés par catégorie, client, produit ou période selon la colonne utilisée"
        )

    if _contains(r"order by\s", lower):
        if _contains(r"order by [^,]+ desc", lower):
            summary.append("Les résultats sont triés du plus élevé au plus faible")
        elif _contains(r"order by [^,]+ asc", lower):
            summary.append("Les résultats sont triés du plus faible au plus élevé")
        else:
            summary.append("Les résultats sont triés selon l'ordre spécifié")

    if _contains(r"limit\s", lower):
        summary.append("Le nombre de lignes retournées est limité")

    if summary:
        parts.append(", puis ".join(summary))
    else:
        parts.append("sans calcul spécial détecté")

    return ". ".join(parts) + "."
