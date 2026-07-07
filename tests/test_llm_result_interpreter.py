import io
import json
import os
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "app"))

from src import llm_result_interpreter
from src import result_interpreter


class TestLlmResultInterpreter(unittest.TestCase):
    def setUp(self):
        self.previous_model = os.environ.get("GEMINI_MODEL")
        self.previous_key = os.environ.get("GEMINI_API_KEY")

    def tearDown(self):
        if self.previous_model is None:
            os.environ.pop("GEMINI_MODEL", None)
        else:
            os.environ["GEMINI_MODEL"] = self.previous_model
        if self.previous_key is None:
            os.environ.pop("GEMINI_API_KEY", None)
        else:
            os.environ["GEMINI_API_KEY"] = self.previous_key

    def _make_response(self, content: str):
        response = MagicMock()
        response.read.return_value = content.encode("utf-8")
        response.__enter__.return_value = response
        return response

    @patch("src.llm_result_interpreter.urllib.request.urlopen")
    def test_llm_interpretation_valid_json(self, mock_urlopen):
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response(
            json.dumps(
                {
                    "interpretation": "Voici une analyse claire.",
                    "key_findings": ["Point A", "Point B"],
                    "business_comment": "Commentaire métier court.",
                    "limitations": "Dépend uniquement des résultats retournés.",
                    "confidence": 0.7,
                }
            )
        )

        df = pd.DataFrame({"produit": ["A", "B"], "quantite": [10, 20]})
        result, metadata = llm_result_interpreter.interpret_results(
            "Quels sont les résultats ?",
            "SELECT produit, quantite FROM ...",
            df,
            "Interprétation locale de test.",
        )

        self.assertEqual(metadata["interpretation_source"], "gemini_api")
        self.assertEqual(metadata["interpretation_fallback_used"], "non")
        self.assertIsNone(metadata["interpretation_error"])
        self.assertEqual(result["interpretation"], "Voici une analyse claire.")
        self.assertEqual(result["key_findings"], ["Point A", "Point B"])

    @patch("src.llm_result_interpreter.urllib.request.urlopen")
    def test_llm_interpretation_invalid_json(self, mock_urlopen):
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response("not a json")

        df = pd.DataFrame({"col": [1, 2]})
        with self.assertRaises(ValueError):
            llm_result_interpreter.interpret_results_with_llm(
                "Question ?",
                "SELECT col FROM ...",
                df,
            )

    def test_missing_gemini_api_key(self):
        os.environ.pop("GEMINI_API_KEY", None)
        df = pd.DataFrame({"col": [1, 2]})

        with self.assertRaises(EnvironmentError):
            llm_result_interpreter.interpret_results_with_llm(
                "Question ?",
                "SELECT col FROM ...",
                df,
            )

    @patch("src.llm_result_interpreter.urllib.request.urlopen")
    def test_empty_dataframe_prompt(self, mock_urlopen):
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response(
            json.dumps(
                {
                    "interpretation": "Aucun résultat n'a été retourné.",
                    "key_findings": [],
                    "business_comment": "Le résultat est vide.",
                    "limitations": "Interprétation limitée par l'absence de données.",
                    "confidence": 0.2,
                }
            )
        )

        df = pd.DataFrame({"col": [], "autre": []})
        result, metadata = llm_result_interpreter.interpret_results(
            "Question vide ?",
            "SELECT col FROM ...",
            df,
            "Interprétation locale si vide.",
        )

        self.assertEqual(metadata["interpretation_source"], "gemini_api")
        self.assertEqual(result["interpretation"], "Aucun résultat n'a été retourné.")

    @patch("src.llm_result_interpreter.urllib.request.urlopen")
    def test_result_preview_is_limited_to_20_rows(self, mock_urlopen):
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.return_value = self._make_response(
            json.dumps(
                {
                    "interpretation": "Analyse sur 20 lignes maximum.",
                    "key_findings": ["Limiter les lignes"],
                    "business_comment": "Vérification de la limite.",
                    "limitations": "Aperçu limité à 20 lignes.",
                    "confidence": 0.8,
                }
            )
        )

        df = pd.DataFrame({"id": list(range(25)), "valeur": list(range(25))})
        llm_result_interpreter.interpret_results(
            "Question avec 25 lignes ?",
            "SELECT id, valeur FROM ...",
            df,
            "Interprétation locale de test.",
        )

        request_arg = mock_urlopen.call_args[0][0]
        body = json.loads(request_arg.data.decode("utf-8"))
        prompt_text = body["contents"][0]["parts"][0]["text"]
        self.assertIn("Aperçu des premières lignes (max 20)", prompt_text)
        self.assertIn('"id": 0', prompt_text)
        self.assertIn('"id": 19', prompt_text)
        self.assertNotIn('"id": 20', prompt_text)

    @patch("src.llm_result_interpreter.urllib.request.urlopen")
    def test_fallback_to_local_interpreter_on_gemini_error(self, mock_urlopen):
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.side_effect = RuntimeError("Gemini indisponible")

        df = pd.DataFrame({"produit": ["A", "B"], "quantite": [10, 20]})
        basic = result_interpreter.interpret_result("Question ?", df)
        result, metadata = llm_result_interpreter.interpret_results(
            "Question ?",
            "SELECT produit, quantite FROM ...",
            df,
            basic,
            disable_fallback=False,
        )

        self.assertEqual(metadata["interpretation_source"], "rules_interpreter")
        self.assertEqual(metadata["interpretation_fallback_used"], "oui")
        self.assertIn("Interprétation locale", result["business_comment"])

    @patch("src.llm_result_interpreter.urllib.request.urlopen")
    def test_strict_no_fallback_on_gemini_error(self, mock_urlopen):
        os.environ["GEMINI_MODEL"] = "gemini-2.5-flash-lite"
        os.environ["GEMINI_API_KEY"] = "test-key"

        mock_urlopen.side_effect = RuntimeError("Gemini indisponible")

        df = pd.DataFrame({"produit": ["A", "B"], "quantite": [10, 20]})
        with self.assertRaises(RuntimeError):
            llm_result_interpreter.interpret_results(
                "Question ?",
                "SELECT produit, quantite FROM ...",
                df,
                "Interprétation locale de test.",
                disable_fallback=True,
            )


if __name__ == "__main__":
    unittest.main()
