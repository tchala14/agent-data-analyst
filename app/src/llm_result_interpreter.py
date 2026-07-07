from __future__ import annotations

import io
import json
import os
import urllib.error
import urllib.request
from typing import Any

import pandas as pd
from src.llm_sql_generator import _extract_candidate_text


def _format_preview_rows(dataframe: pd.DataFrame, max_rows: int = 20) -> list[dict[str, Any]]:
    rows = []
    for _, row in dataframe.head(max_rows).iterrows():
        formatted_row: dict[str, Any] = {}
        for column, value in row.items():
            if pd.isna(value):
                formatted_row[column] = None
            elif isinstance(value, (int, float, bool, str)):
                formatted_row[column] = value
            else:
                formatted_row[column] = str(value)
        rows.append(formatted_row)
    return rows


def _build_prompt(
    question: str,
    sql: str,
    dataframe: pd.DataFrame,
    basic_interpretation: str | None = None,
) -> str:
    nb_rows = len(dataframe) if dataframe is not None else 0
    nb_cols = len(dataframe.columns) if dataframe is not None else 0
    column_types = []
    if dataframe is not None:
        for column in dataframe.columns:
            dtype = str(dataframe[column].dtype)
            column_types.append(f"{column} ({dtype})")

    prompt_parts = [
        "Tu es un analyste de données professionnel.",
        "Interprète le résultat ci-dessous comme un vrai analyste métier, en français.",
        "Le ton doit être clair, professionnel, utile pour un utilisateur non technique et orienté décision.",
        "Ne donne pas d'informations qui ne sont pas présentes dans les données retournées.",
        "Ne fais pas de tendance temporelle si aucune colonne de date n'est présente.",
        "Ne recommande pas excessivement si les données sont trop limitées.",
        "Réponds uniquement par un objet JSON brut valide, sans texte avant ni après.",
    ]

    prompt_parts.extend(
        [
            f"Question utilisateur : {question}",
            f"Requête SQL exécutée : {sql}",
            f"Nombre de lignes : {nb_rows}",
            f"Nombre de colonnes : {nb_cols}",
            f"Colonnes : {', '.join(column_types) if column_types else 'Aucune colonne.'}",
        ]
    )

    if dataframe is None or dataframe.empty:
        prompt_parts.append("Le résultat est vide.")
    else:
        preview_rows = _format_preview_rows(dataframe, max_rows=20)
        prompt_parts.append("Aperçu des premières lignes (max 20) :")
        prompt_parts.append(json.dumps(preview_rows, ensure_ascii=False, indent=2))

        numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
        if numeric_columns:
            stats: dict[str, dict[str, float]] = {}
            for column in numeric_columns:
                column_data = dataframe[column].dropna()
                if column_data.empty:
                    continue
                stats[column] = {
                    "total": float(column_data.sum()),
                    "average": float(column_data.mean()),
                    "minimum": float(column_data.min()),
                    "maximum": float(column_data.max()),
                }
            prompt_parts.append("Statistiques numériques :")
            prompt_parts.append(json.dumps(stats, ensure_ascii=False, indent=2))

    if basic_interpretation:
        prompt_parts.append("Interprétation déterministe existante :")
        prompt_parts.append(basic_interpretation)

    prompt_parts.append(
        "La réponse doit être strictement au format JSON suivant :\n"
        "{\n"
        "  \"interpretation\": \"Petit paragraphe analytique en français\",\n"
        "  \"key_findings\": [\"point clé 1\", \"point clé 2\"],\n"
        "  \"business_comment\": \"Commentaire métier court\",\n"
        "  \"limitations\": \"Limite principale de l’interprétation\",\n"
        "  \"confidence\": 0.0\n"
        "}"
    )

    return "\n".join(prompt_parts)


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
            "temperature": 0.2,
            "response_mime_type": "application/json",
        },
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini HTTP {exc.code}: {error_body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Erreur réseau Gemini : {exc.reason}") from exc


def _parse_response(raw_response: str) -> dict[str, Any]:
    try:
        response_json = json.loads(raw_response)
    except json.JSONDecodeError as exc:
        raise ValueError("Réponse Gemini invalide : JSON non analysable.") from exc

    if isinstance(response_json, dict) and "interpretation" not in response_json:
        candidate_text = ""
        if "candidates" in response_json or "output" in response_json:
            candidate_text = _extract_candidate_text(response_json)
        if candidate_text:
            try:
                response_json = json.loads(candidate_text)
            except json.JSONDecodeError as exc:
                raise ValueError("Réponse Gemini invalide : JSON interne non analysable.") from exc

    if not isinstance(response_json, dict):
        raise ValueError("Réponse Gemini invalide : format inattendu.")

    required_fields = [
        "interpretation",
        "key_findings",
        "business_comment",
        "limitations",
        "confidence",
    ]
    missing_fields = [field for field in required_fields if field not in response_json]
    if missing_fields:
        raise ValueError(
            f"Réponse Gemini invalide : champs manquants {', '.join(missing_fields)}."
        )

    interpretation = response_json["interpretation"]
    key_findings = response_json["key_findings"]
    business_comment = response_json["business_comment"]
    limitations = response_json["limitations"]
    confidence = response_json["confidence"]

    if not isinstance(interpretation, str) or not interpretation.strip():
        raise ValueError("Réponse Gemini invalide : 'interpretation' doit être une chaîne non vide.")
    if not isinstance(key_findings, list) or not all(isinstance(item, str) for item in key_findings):
        raise ValueError("Réponse Gemini invalide : 'key_findings' doit être une liste de chaînes.")
    if not isinstance(business_comment, str):
        raise ValueError("Réponse Gemini invalide : 'business_comment' doit être une chaîne.")
    if not isinstance(limitations, str):
        raise ValueError("Réponse Gemini invalide : 'limitations' doit être une chaîne.")
    if not isinstance(confidence, (int, float)):
        raise ValueError("Réponse Gemini invalide : 'confidence' doit être un nombre.")

    return {
        "interpretation": interpretation.strip(),
        "key_findings": key_findings,
        "business_comment": business_comment.strip(),
        "limitations": limitations.strip(),
        "confidence": float(confidence),
    }


def interpret_results_with_llm(
    question: str,
    sql: str,
    dataframe: pd.DataFrame,
    basic_interpretation: str | None = None,
) -> dict[str, Any]:
    prompt = _build_prompt(question, sql, dataframe, basic_interpretation)
    raw_response = _call_gemini_api(prompt)
    return _parse_response(raw_response)


def interpret_results(
    question: str,
    sql: str,
    dataframe: pd.DataFrame,
    basic_interpretation: str | None = None,
    disable_fallback: bool = False,
) -> tuple[dict[str, Any], dict[str, Any]]:
    metadata = {
        "interpretation_source": "rules_interpreter",
        "interpretation_fallback_used": "non",
        "interpretation_error": None,
    }
    try:
        llm_result = interpret_results_with_llm(question, sql, dataframe, basic_interpretation)
        metadata["interpretation_source"] = "gemini_api"
        metadata["interpretation_fallback_used"] = "non"
        return llm_result, metadata
    except Exception as exc:
        metadata["interpretation_error"] = str(exc)
        if disable_fallback:
            metadata["interpretation_source"] = "gemini_api"
            metadata["interpretation_fallback_used"] = "non"
            raise
        metadata["interpretation_source"] = "rules_interpreter"
        metadata["interpretation_fallback_used"] = "oui"
        fallback_result = {
            "interpretation": basic_interpretation or "Interprétation locale disponible.",
            "key_findings": [],
            "business_comment": "Interprétation locale utilisée après échec de Gemini.",
            "limitations": "Interprétation basée uniquement sur le résultat local plutôt que sur Gemini.",
            "confidence": 0.0,
        }
        return fallback_result, metadata
