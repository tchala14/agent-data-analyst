import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "app"))

from src.sql_explainer import explain_sql


class TestSqlExplainer(unittest.TestCase):
    def test_explain_sum_query(self):
        sql = "SELECT SUM(quantity * unit_price) FROM orders"
        result = explain_sql(sql)
        self.assertIn("total à partir des quantités et des prix unitaires", result)

    def test_explain_count_query(self):
        sql = "SELECT COUNT(*) FROM orders WHERE status = 'paid'"
        result = explain_sql(sql)
        self.assertIn("compte le nombre d'éléments", result)
        self.assertIn("filtrant les lignes selon des conditions", result)

    def test_explain_group_by_query(self):
        sql = "SELECT customer_id, SUM(amount) FROM orders GROUP BY customer_id"
        result = explain_sql(sql)
        self.assertIn("regroupés par catégorie, client, produit ou période", result)

    def test_explain_order_by_desc_query(self):
        sql = "SELECT product_name, total FROM sales ORDER BY total DESC LIMIT 5"
        result = explain_sql(sql)
        self.assertIn("triés du plus élevé au plus faible", result)
        self.assertIn("nombre de lignes retournées est limité", result)

    def test_explain_join_query(self):
        sql = "SELECT c.name, o.total FROM customers c JOIN orders o ON c.id = o.customer_id"
        result = explain_sql(sql)
        self.assertIn("combine plusieurs tables avec une jointure", result)

    def test_explain_empty_query(self):
        result = explain_sql("")
        self.assertIn("vide ou invalide", result)


if __name__ == "__main__":
    unittest.main()
