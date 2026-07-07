import io
import json
import os
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "app"))

from src import llm_sql_generator, sql_generator


class TestLlmSqlGenerator(unittest.TestCase):
    def setUp(self):
        self.previous_model = os.environ.get("GEMINI_MODEL")
        self.previous_key = os.environ.get("GEMINI_API_KEY")

    def tearDown(self):
        self._restore_env("GEMINI_MODEL", self.previous_model)
        self._restore_env("GEMINI_API_KEY", self.previous_key)

    def _restore_env(self, key, value):
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value

    def _make_response(self, content: str):
        response = MagicMock()
        response.read.return_value = content.encode("utf-8")
        response.__enter__.return_value = response
        return response

    @patch("src.llm_sql_generator.urllib.request.urlopen")
    def test_gemini_valid_json(self, mock_urlopen):

        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response(
            '{"sql": "SELECT 1", "explanation": "Test", "confidence": 0.9}'
        )

        sql = llm_sql_generator.generate_sql_with_llm("Quel est le chiffre d'affaires ?", llm_sql_generator.SCHEMA_CONTEXT)
        self.assertEqual(sql, "SELECT 1")

    @patch("src.llm_sql_generator.urllib.request.urlopen")
    def test_gemini_request_payload_format(self, mock_urlopen):
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response(
            '{"sql": "SELECT 1", "explanation": "Test", "confidence": 0.9}'
        )

        sql = llm_sql_generator.generate_sql_with_llm("Quel est le chiffre d'affaires ?", llm_sql_generator.SCHEMA_CONTEXT)
        self.assertEqual(sql, "SELECT 1")

        self.assertEqual(mock_urlopen.call_count, 1)
        request_arg = mock_urlopen.call_args[0][0]
        self.assertIn("Content-type", request_arg.headers)
        self.assertEqual(request_arg.headers["Content-type"], "application/json")
        body = json.loads(request_arg.data.decode("utf-8"))
        self.assertIn("contents", body)
        self.assertNotIn("instances", body)
        self.assertNotIn("responseMimeType", body)
        self.assertNotIn("response_schema", body)
        self.assertNotIn("responseSchema", body)
        self.assertIn("generationConfig", body)
        self.assertEqual(body["generationConfig"]["response_mime_type"], "application/json")

    @patch("src.llm_sql_generator.urllib.request.urlopen")
    def test_gemini_http_error_includes_body(self, mock_urlopen):
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        http_error_body = b'{"error":"Bad Request - payload invalide"}'
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="https://example.com",
            code=400,
            msg="Bad Request",
            hdrs=None,
            fp=io.BytesIO(http_error_body),
        )

        with self.assertRaises(RuntimeError) as context:
            llm_sql_generator.generate_sql_with_llm("Quel est le chiffre d'affaires ?", llm_sql_generator.SCHEMA_CONTEXT)

        self.assertIn("Gemini HTTP 400", str(context.exception))
        self.assertIn("Bad Request - payload invalide", str(context.exception))
        self.assertNotIn("test-key", str(context.exception))

    @patch("src.llm_sql_generator.urllib.request.urlopen")
    def test_gemini_invalid_json(self, mock_urlopen):

        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response("not a json")

        with self.assertRaises(ValueError) as context:
            llm_sql_generator.generate_sql_with_llm("Quel est le chiffre d'affaires ?", llm_sql_generator.SCHEMA_CONTEXT)

        self.assertIn("Réponse Gemini invalide", str(context.exception))

    @patch("src.llm_sql_generator.urllib.request.urlopen")
    def test_gemini_missing_sql_key(self, mock_urlopen):

        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response(
            '{"explanation": "Pas de sql", "confidence": 0.5}'
        )

        with self.assertRaises(ValueError) as context:
            llm_sql_generator.generate_sql_with_llm("Quel est le chiffre d'affaires ?", llm_sql_generator.SCHEMA_CONTEXT)

        self.assertIn("champs manquants sql", str(context.exception))

    @patch("src.llm_sql_generator.urllib.request.urlopen")
    def test_gemini_empty_sql(self, mock_urlopen):

        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response(
            '{"sql": "", "explanation": "Vide", "confidence": 0.0}'
        )

        with self.assertRaises(ValueError) as context:
            llm_sql_generator.generate_sql_with_llm("Quel est le chiffre d'affaires ?", llm_sql_generator.SCHEMA_CONTEXT)

        self.assertIn("SQL vide", str(context.exception))

    def test_missing_gemini_api_key_fallback(self):

        os.environ.pop("GEMINI_API_KEY", None)

        with self.assertRaises(EnvironmentError) as context:
            llm_sql_generator.generate_sql_with_llm("Quel est le chiffre d'affaires ?", llm_sql_generator.SCHEMA_CONTEXT)

        self.assertIn("GEMINI_API_KEY manquant", str(context.exception))

    @patch("src.llm_sql_generator.urllib.request.urlopen")
    def test_fallback_to_rules_on_gemini_error(self, mock_urlopen):
        os.environ["SQL_GENERATION_MODE"] = "llm"
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.side_effect = RuntimeError("Gemini unreachable")

        metadata = sql_generator.generate_sql_from_question("Quels sont les 5 produits les plus vendus ?")
        self.assertEqual(metadata["mode_demande"], "llm")
        self.assertEqual(metadata["source_reelle"], "rules_fallback")
        self.assertEqual(metadata["fallback_utilise"], "oui")
        self.assertIsNotNone(metadata["sql"])
        self.assertIn("LIMIT 5", metadata["sql"])
        self.assertIn("ORDER BY quantite_vendue DESC", metadata["sql"])
