import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "app"))

from src.llm_sql_generator import generate_sql_with_llm, SCHEMA_CONTEXT


def main() -> int:
    if os.getenv("SQL_GENERATION_MODE", "").lower().strip() != "llm":
        print("Erreur : SQL_GENERATION_MODE doit être défini sur 'llm'.")
        return 1

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Erreur : GEMINI_API_KEY n'est pas défini.")
        return 1

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
    print("GEMINI_API_KEY est définie.")
    print(f"gemini_model: {model}")

    question = "Quel est le chiffre d'affaires par mois ?"
    try:
        sql = generate_sql_with_llm(question, SCHEMA_CONTEXT)
        print("Gemini a répondu correctement avec du SQL.")
        print("---")
        print("source_reelle: gemini_api")
        print("sql:")
        print(sql)
        return 0
    except Exception as exc:
        print("Erreur lors de l'appel Gemini :")
        print(str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
