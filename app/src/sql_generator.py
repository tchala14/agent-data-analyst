def generate_sql_from_question(question: str) -> str:
    """Version temporaire sans LLM.

    Cette fonction permet de tester le prototype avant d'integrer un modele IA.
    Ensuite, elle pourra etre remplacee par un appel a Ollama ou a une API LLM.
    """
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

    return """
    SELECT
        o.order_id,
        o.order_date,
        c.customer_name,
        c.country
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    ORDER BY o.order_date DESC
    LIMIT 20
    """
