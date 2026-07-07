import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "app"))

from src import sql_generator, sql_validator


class TestSqlComponents(unittest.TestCase):
    def setUp(self):
        self.previous_mode = os.environ.get("SQL_GENERATION_MODE")

    def tearDown(self):
        if self.previous_mode is None:
            os.environ.pop("SQL_GENERATION_MODE", None)
        else:
            os.environ["SQL_GENERATION_MODE"] = self.previous_mode

    def test_generate_sql_rules_mode(self):
        os.environ["SQL_GENERATION_MODE"] = "rules"
        metadata = sql_generator.generate_sql_from_question("Quels sont les 5 produits les plus vendus ?")
        self.assertIsNotNone(metadata)
        self.assertEqual(metadata["mode_demande"], "rules")
        self.assertEqual(metadata["source_reelle"], "rules")
        self.assertEqual(metadata["fallback_utilise"], "non")
        self.assertIsNotNone(metadata["sql"])
        self.assertIn("ORDER BY quantite_vendue DESC", metadata["sql"])
        self.assertIn("LIMIT 5", metadata["sql"])

    @patch("src.sql_generator.generate_sql_with_llm")
    def test_generate_sql_llm_mode(self, mock_generate):
        os.environ["SQL_GENERATION_MODE"] = "llm"
        mock_generate.return_value = "SELECT DATE_TRUNC('month', o.order_date)::date AS mois FROM orders o LIMIT 10"

        metadata = sql_generator.generate_sql_from_question("Quel est le chiffre d'affaires par mois ?")
        self.assertIsNotNone(metadata)
        self.assertEqual(metadata["mode_demande"], "llm")
        self.assertEqual(metadata["source_reelle"], "gemini_api")
        self.assertEqual(metadata["fallback_utilise"], "non")
        self.assertIsNotNone(metadata["sql"])
        self.assertIn("DATE_TRUNC('month'", metadata["sql"])

    def test_generate_sql_llm_fallback_to_rules(self):
        os.environ["SQL_GENERATION_MODE"] = "llm"
        original_generator = sql_generator.generate_sql_with_llm

        def failing_generator(question, schema_context):
            raise RuntimeError("Simulated LLM failure")

        sql_generator.generate_sql_with_llm = failing_generator
        try:
            metadata = sql_generator.generate_sql_from_question("Quels sont les 5 produits les plus vendus ?")
            self.assertIsNotNone(metadata)
            self.assertEqual(metadata["mode_demande"], "llm")
            self.assertEqual(metadata["source_reelle"], "rules_fallback")
            self.assertEqual(metadata["fallback_utilise"], "oui")
            self.assertIn("LIMIT 5", metadata["sql"])
            self.assertIn("ORDER BY quantite_vendue DESC", metadata["sql"])
        finally:
            sql_generator.generate_sql_with_llm = original_generator

    def test_generate_sql_llm_strict_no_fallback(self):
        os.environ["SQL_GENERATION_MODE"] = "llm"
        os.environ["DISABLE_LLM_FALLBACK"] = "true"
        original_generator = sql_generator.generate_sql_with_llm

        def failing_generator(question, schema_context):
            raise RuntimeError("Simulated Gemini failure")

        sql_generator.generate_sql_with_llm = failing_generator
        try:
            with self.assertRaises(RuntimeError) as context:
                sql_generator.generate_sql_from_question("Quels sont les 5 produits les plus vendus ?")
            self.assertIn("Simulated Gemini failure", str(context.exception))
        finally:
            sql_generator.generate_sql_with_llm = original_generator
            os.environ.pop("DISABLE_LLM_FALLBACK", None)

    def test_validate_sql_rejects_non_select(self):
        valid, message = sql_validator.validate_sql("DROP TABLE customers")
        self.assertFalse(valid)
        self.assertIn("Seules les requetes SELECT sont autorisees", message)

    def test_add_limit_if_missing(self):
        sql = "SELECT * FROM orders"
        self.assertEqual(sql_validator.add_limit_if_missing(sql), "SELECT * FROM orders LIMIT 100;")

        sql_with_limit = "SELECT * FROM orders LIMIT 10"
        self.assertEqual(sql_validator.add_limit_if_missing(sql_with_limit), "SELECT * FROM orders LIMIT 10;")


if __name__ == "__main__":
    unittest.main()
