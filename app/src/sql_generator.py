from __future__ import annotations

import os

from src.llm_sql_generator import generate_sql_with_llm, SCHEMA_CONTEXT

DEFAULT_MODE = "rules"


def generate_sql_from_question(question: str) -> dict:
    """Génère une requête SQL et renvoie des métadonnées selon le mode configuré."""
    mode = os.getenv("SQL_GENERATION_MODE", DEFAULT_MODE).lower().strip()
    metadata = {
        "mode_demande": mode,
        "source_reelle": "rules",
        "fallback_utilise": "non",
        "erreur_llm": None,
        "sql": None,
    }

    if mode == "llm":
        disable_fallback = os.getenv("DISABLE_LLM_FALLBACK", "false").lower().strip() == "true"
        try:
            sql = generate_sql_with_llm(question, SCHEMA_CONTEXT)
            metadata["sql"] = sql
            metadata["source_reelle"] = "gemini_api"
        except Exception as exc:
            metadata["erreur_llm"] = str(exc)
            if disable_fallback:
                metadata["fallback_utilise"] = "non"
                metadata["source_reelle"] = "gemini_api"
                raise
            metadata["fallback_utilise"] = "oui"
            metadata["source_reelle"] = "rules_fallback"
            metadata["sql"] = generate_sql_from_question_rules(question)
    else:
        metadata["sql"] = generate_sql_from_question_rules(question)

    return metadata


def generate_sql_from_question_rules(question: str) -> str | None:
    q = question.lower()

    if "chiffre" in q or "revenu" in q or "ventes par mois" in q:
        return """
        SELECT
            DATE_TRUNC('month', o.order_date)::date AS mois,
            SUM(oi.quantity * oi.unit_price) AS chiffre_affaires
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        GROUP BY mois
        ORDER BY mois
        """

    if "produit" in q and ("vendu" in q or "top" in q or "meilleur" in q):
        return """
        SELECT
            p.product_name,
            SUM(oi.quantity) AS quantite_vendue,
            SUM(oi.quantity * oi.unit_price) AS chiffre_affaires
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        GROUP BY p.product_name
        ORDER BY quantite_vendue DESC
        LIMIT 5
        """

    if "client" in q:
        return """
        SELECT
            c.customer_name,
            c.country,
            SUM(oi.quantity * oi.unit_price) AS chiffre_affaires
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        JOIN order_items oi ON o.order_id = oi.order_id
        GROUP BY c.customer_name, c.country
        ORDER BY chiffre_affaires DESC
        """

    if "pays" in q or "region" in q or "région" in q:
        return """
        SELECT
            c.country,
            SUM(oi.quantity * oi.unit_price) AS chiffre_affaires
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        JOIN order_items oi ON o.order_id = oi.order_id
        GROUP BY c.country
        ORDER BY chiffre_affaires DESC
        """

    return None
