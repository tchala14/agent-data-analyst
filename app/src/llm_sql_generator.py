from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

"""Gemini API integration for PostgreSQL SQL generation."""

SCHEMA_CONTEXT = """
Tables:
- categories(category_id, category_name)
- customers(customer_id, customer_name, country, city)
- products(product_id, product_name, category_id, unit_price)
- orders(order_id, customer_id, order_date)
- order_items(order_item_id, order_id, product_id, quantity, unit_price)

Relations:
- orders.customer_id -> customers.customer_id
- order_items.order_id -> orders.order_id
- order_items.product_id -> products.product_id
- products.category_id -> categories.category_id
"""

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = PROJECT_ROOT / "docs" / "schema_context.md"


def _load_schema_context(schema_context: str) -> str:
    if SCHEMA_FILE.exists():
        return SCHEMA_FILE.read_text()
    return schema_context


def _build_prompt(question: str, schema_context: str) -> str:
    return f"""Rôle : générateur SQL PostgreSQL.

Question utilisateur : {question}

Contexte du schéma :
{schema_context}

Règles strictes :
- Retourner uniquement une requête SELECT.
- Ne jamais générer INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE.
- Ne jamais générer plusieurs requêtes.
- Utiliser uniquement les tables et colonnes du schéma.
- Ajouter LIMIT si plusieurs lignes peuvent être retournées.
- Ne pas entourer la réponse avec ```json ou ``` ; retourner uniquement l'objet JSON brut.
- Retourner uniquement un objet JSON valide, sans texte avant ni après.
- Retourner une réponse JSON stricte.

La réponse doit être exactement le JSON suivant :
{{
  "sql": "SELECT ...",
  "explanation": "Explication courte",
  "confidence": 0.0
}}
"""


def _extract_candidate_text(response_json: dict) -> str:
    def _extract_from_content(content):
        if isinstance(content, str):
            return content
        if isinstance(content, dict):
            if "text" in content and isinstance(content["text"], str):
                return content["text"]
            if "parts" in content and isinstance(content["parts"], list):
                return "".join(
                    part.get("text", "") if isinstance(part, dict) else str(part)
                    for part in content["parts"]
                )
        if isinstance(content, list):
            for item in content:
                text = _extract_from_content(item)
                if text:
                    return text
        return ""

    candidates = response_json.get("candidates")
    if isinstance(candidates, list) and candidates:
        candidate = candidates[0]
        if isinstance(candidate, dict):
            if "output" in candidate and isinstance(candidate["output"], str):
                return candidate["output"]
            content = candidate.get("content")
            extracted = _extract_from_content(content)
            if extracted:
                return extracted
    if "output" in response_json and isinstance(response_json["output"], str):
        return response_json["output"]
    raise ValueError("Réponse Gemini invalide : impossible d'extraire le texte de génération.")


def _call_gemini_api(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("GEMINI_API_KEY manquant pour le mode Gemini.")

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        f"?key={api_key}"
    )

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": prompt,
                    }
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "response_mime_type": "application/json",
        },
    }
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini HTTP {e.code}: {error_body}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Erreur réseau Gemini : {e.reason}") from e


def generate_sql_with_llm(question: str, schema_context: str) -> str:
    prompt = _build_prompt(question, _load_schema_context(schema_context))
    raw_response = _call_gemini_api(prompt)

    try:
        response_json = json.loads(raw_response)
    except json.JSONDecodeError as exc:
        raise ValueError("Réponse Gemini invalide : JSON non analysable.") from exc

    if isinstance(response_json, dict):
        if "sql" not in response_json:
            candidate_text = ""
            if "candidates" in response_json or "output" in response_json:
                candidate_text = _extract_candidate_text(response_json)
            if candidate_text:
                try:
                    response_json = json.loads(candidate_text)
                except json.JSONDecodeError as exc:
                    raise ValueError("Réponse Gemini invalide : JSON interne non analysable.") from exc

        if not isinstance(response_json, dict):
            raise ValueError("Réponse Gemini invalide : JSON interne n'est pas un objet.")

        missing_fields = [
            key for key in ("sql", "explanation", "confidence") if key not in response_json
        ]
        if missing_fields:
            raise ValueError(
                f"Réponse Gemini invalide : champs manquants {', '.join(missing_fields)}."
            )

        sql = response_json["sql"]
        explanation = response_json["explanation"]
        confidence = response_json["confidence"]
    else:
        raise ValueError("Réponse Gemini invalide : format inattendu.")

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL vide retourné par Gemini.")
    if not isinstance(explanation, str):
        raise ValueError("Réponse Gemini invalide : 'explanation' doit être une chaîne.")
    if not isinstance(confidence, (int, float)):
        raise ValueError("Réponse Gemini invalide : 'confidence' doit être un nombre.")

    return sql.strip()
