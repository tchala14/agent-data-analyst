import unittest
from src.sql_validator import validate_sql, add_limit_if_missing


class TestSqlValidator(unittest.TestCase):
    def test_select_simple_accepted(self):
        ok, msg = validate_sql("SELECT * FROM customers")
        self.assertTrue(ok)

    def test_select_without_limit_gets_limit(self):
        sql = "SELECT * FROM orders"
        out = add_limit_if_missing(sql, limit=100)
        self.assertTrue(out.strip().upper().endswith("LIMIT 100;"))

    def test_with_select_accepted(self):
        sql = "WITH s AS (SELECT 1 AS x) SELECT * FROM s"
        ok, msg = validate_sql(sql)
        self.assertTrue(ok)

    def test_with_select_without_limit_gets_limit(self):
        sql = "WITH s AS (SELECT 1 AS x) SELECT * FROM s"
        out = add_limit_if_missing(sql, limit=50)
        self.assertTrue(out.strip().upper().endswith("LIMIT 50;"))

    def test_with_containing_delete_rejected(self):
        sql = "WITH d AS (DELETE FROM customers RETURNING *) SELECT * FROM d"
        ok, msg = validate_sql(sql)
        self.assertFalse(ok)
        self.assertIn("Mot-cle interdit", msg)

    def test_drop_rejected(self):
        ok, msg = validate_sql("DROP TABLE customers")
        self.assertFalse(ok)

    def test_update_rejected(self):
        ok, msg = validate_sql("UPDATE customers SET name='x'")
        self.assertFalse(ok)

    def test_multiple_statements_rejected(self):
        ok, msg = validate_sql("SELECT 1; DROP TABLE customers;")
        self.assertFalse(ok)

    def test_markdown_fence_cleaned(self):
        sql = "```sql\nSELECT * FROM orders\n```"
        ok, msg = validate_sql(sql)
        self.assertTrue(ok)

    def test_empty_rejected(self):
        ok, msg = validate_sql("")
        self.assertFalse(ok)


if __name__ == '__main__':
    unittest.main()
