import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "app"))

from src.result_interpreter import interpret_result


class TestResultInterpreter(unittest.TestCase):
    def test_empty_dataframe(self):
        df = pd.DataFrame(columns=["a", "b"])
        result = interpret_result("Test", df)
        self.assertIn("n’a retourné aucun résultat", result)

    def test_text_and_numeric_dataframe(self):
        df = pd.DataFrame(
            {
                "produit": ["A", "B", "C"],
                "chiffre_affaires": [1000, 2500, 750],
            }
        )
        result = interpret_result("Quel produit rapporte le plus ?", df)
        self.assertIn("L’indicateur principal analysé est chiffre_affaires", result)
        self.assertIn("La valeur la plus élevée est observée pour B", result)
        self.assertIn("La moyenne observée est de 1 416,67", result)

    def test_numeric_dataframe(self):
        df = pd.DataFrame({"valeur": [10, 20, 30]})
        result = interpret_result("Analyse numérique", df)
        self.assertIn("Le résultat présente 3 ligne(s) et 1 colonne(s)", result)
        self.assertIn("totalise 60,00", result)
        self.assertIn("moyenne de 20,00", result)
        self.assertIn("minimum de 10,00", result)
        self.assertIn("maximum de 30,00", result)

    def test_text_only_dataframe(self):
        df = pd.DataFrame({"ville": ["Paris", "Lyon", "Paris"]})
        result = interpret_result("Analyse texte", df)
        self.assertIn("Le résultat contient 2 éléments distincts", result)
        self.assertIn("Les principales colonnes retournées sont : ville", result)

    def test_multiple_numeric_columns(self):
        df = pd.DataFrame({"montant": [100, 200], "quantite": [5, 15]})
        result = interpret_result("Analyse multi numérique", df)
        self.assertIn("Le résultat présente 2 ligne(s) et 2 colonne(s)", result)
        self.assertIn("totalise 300,00", result)
        self.assertIn("moyenne de 150,00", result)


if __name__ == "__main__":
    unittest.main()
