import os
import sys
from pathlib import Path

import streamlit as st
import plotly.express as px

APP_ROOT = Path(__file__).resolve().parent
SRC_ROOT = APP_ROOT / "src"
# Ensure the `app/` and `app/src/` folders are on sys.path so `src` is importable as a package
sys.path.insert(0, str(SRC_ROOT))
sys.path.insert(0, str(APP_ROOT))

from src.sql_generator import generate_sql_from_question
from src.sql_validator import validate_sql, add_limit_if_missing
from src.llm_result_interpreter import interpret_results
from src.query_executor import execute_query
from src.result_interpreter import interpret_result
from src.sql_explainer import explain_sql

PREDEFINED_QUESTIONS = [
    {
        "label": "Quels sont les 5 produits les plus vendus ?",
        "intent": "Top produits par quantité vendue",
    },
    {
        "label": "Quel est le chiffre d'affaires par mois ?",
        "intent": "Chiffre d'affaires mensuel",
    },
    {
        "label": "Quel est le chiffre d'affaires par client ?",
        "intent": "Revenu par client",
    },
    {
        "label": "Quel est le chiffre d'affaires par pays ?",
        "intent": "Revenu par pays",
    },
]

DEFAULT_MODE = os.getenv("SQL_GENERATION_MODE", "rules").lower().strip()

if "generation_mode" not in st.session_state:
    st.session_state.generation_mode = DEFAULT_MODE

if "question_history" not in st.session_state:
    st.session_state.question_history = []

if "question_input" not in st.session_state:
    st.session_state.question_input = ""

st.set_page_config(page_title="Agent Data Analyst", layout="wide")

st.sidebar.title("Agent Data Analyst")
st.sidebar.markdown(
    """
**Prototype d'analyse décisionnelle**

- Objectif : analyser des données de ventes.
- Base : PostgreSQL locale.
- Requêtes autorisées : uniquement `SELECT`.
"""
)

st.sidebar.markdown("---")
selected_mode = st.sidebar.selectbox(
    "Mode de génération SQL",
    ["rules", "llm"],
    index=0 if st.session_state.generation_mode == "rules" else 1,
)

if selected_mode != st.session_state.generation_mode:
    st.session_state.generation_mode = selected_mode
    os.environ["SQL_GENERATION_MODE"] = selected_mode

st.sidebar.markdown(f"**Mode actif :** `{st.session_state.generation_mode}`")
st.sidebar.markdown("---")

st.sidebar.markdown("### Questions analytiques prédéfinies")
question_options = [item["label"] for item in PREDEFINED_QUESTIONS]
selected_question = st.sidebar.selectbox("Choisir une question", question_options)

if st.sidebar.button("Charger cette question"):
    st.session_state.question_input = selected_question

st.sidebar.markdown("---")
st.sidebar.subheader("Historique de session")
if st.session_state.question_history:
    for item in reversed(st.session_state.question_history[-10:]):
        status = "✅ Valide" if item["valid"] else "❌ Refusée"
        st.sidebar.markdown(f"**Question :** {item['question']}")
        if item["sql"]:
            st.sidebar.code(item["sql"], language="sql")
        st.sidebar.markdown(f"- Statut : {status}")
        st.sidebar.markdown(f"- Message : {item['message']}")
        st.sidebar.markdown("---")
else:
    st.sidebar.write("Aucune question posée pour l'instant.")

st.title("Prototype d'agent intelligent d'aide à l'analyse décisionnelle")

st.markdown("## Question utilisateur")
question = st.text_input(
    "Question",
    placeholder="Ex. Quels sont les 5 produits les plus vendus ?",
    key="question_input",
)

analyze = st.button("Analyser")

st.markdown("## Mode de génération SQL utilisé")
st.info(f"Mode actif : `{st.session_state.generation_mode}`")

if analyze:
    if not question.strip():
        st.warning("Entre une question avant de lancer l'analyse.")
    else:
        os.environ["SQL_GENERATION_MODE"] = st.session_state.generation_mode
        try:
            metadata = generate_sql_from_question(question)
            sql = metadata.get("sql")
        except Exception as exc:
            metadata = {
                "mode_demande": st.session_state.generation_mode,
                "source_reelle": "gemini_api",
                "fallback_utilise": "non",
                "erreur_llm": str(exc),
                "sql": None,
            }
            sql = None

        st.markdown("## Requête SQL générée")
        if sql is None:
            st.info("Aucune requête SQL n'a pu être générée pour cette question.")
            if metadata.get("erreur_llm"):
                st.error("Erreur LLM : " + metadata.get("erreur_llm"))
        else:
            st.code(sql, language="sql")

        model_used = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
        disable_fallback = os.getenv("DISABLE_LLM_FALLBACK", "false").lower().strip() == "true"

        st.markdown("## Métadonnées de génération SQL")
        st.write(
            {
                "mode_demande": metadata.get("mode_demande"),
                "source_reelle": metadata.get("source_reelle"),
                "fallback_utilise": metadata.get("fallback_utilise"),
                "erreur_llm": metadata.get("erreur_llm"),
                "gemini_model": model_used,
                "disable_llm_fallback": "oui" if disable_fallback else "non",
            }
        )

        if sql is None:
            is_valid = False
            validation_message = (
                "Question non comprise. Essayez une question sur les ventes, les produits, les clients ou les pays."
            )
            st.markdown("## Statut de validation")
            st.error(validation_message)
            st.info(
                "Exemples : 'Quels sont les 5 produits les plus vendus ?', 'Quel est le chiffre d'affaires par mois ?'."
            )
        else:
            is_valid, validation_message = validate_sql(sql)
            st.markdown("## Statut de validation")
            if is_valid:
                st.success("Requête valide. " + validation_message)
            else:
                st.error("Requête invalide. " + validation_message)
                st.info("Vérifiez que la requête est une seule instruction SELECT sans mots-clés dangereux.")

        history_item = {
            "question": question,
            "sql": sql,
            "valid": is_valid,
            "message": validation_message,
            "mode_demande": metadata.get("mode_demande"),
            "source_reelle": metadata.get("source_reelle"),
            "fallback_utilise": metadata.get("fallback_utilise"),
            "erreur_llm": metadata.get("erreur_llm"),
        }
        st.session_state.question_history.append(history_item)

        if sql is not None and is_valid:
            safe_sql = add_limit_if_missing(sql)
            try:
                df = execute_query(safe_sql)

                st.markdown("## Résultats tabulaires")
                st.dataframe(df, use_container_width=True)

                st.markdown("## Explication de la requête SQL")
                st.info(explain_sql(sql))

                st.markdown("## Interprétation analytique")
                basic_interpretation = interpret_result(question, df)
                interpretation_mode = st.session_state.generation_mode
                interpretation_data = {
                    "interpretation": basic_interpretation,
                    "key_findings": [],
                    "business_comment": "Interprétation locale basée sur le résultat.",
                    "limitations": "Interprétation locale générée par le moteur de règles.",
                    "confidence": 0.0,
                }
                interpretation_meta = {
                    "interpretation_source": "rules_interpreter",
                    "interpretation_fallback_used": "non",
                    "interpretation_error": None,
                }
                if interpretation_mode == "llm":
                    disable_interpretation_fallback = (
                        os.getenv("DISABLE_LLM_INTERPRETATION_FALLBACK", "false")
                        .lower()
                        .strip()
                        == "true"
                    )
                    try:
                        interpretation_data, interpretation_meta = interpret_results(
                            question,
                            sql,
                            df,
                            basic_interpretation,
                            disable_interpretation_fallback,
                        )
                    except Exception as exc:
                        interpretation_meta = {
                            "interpretation_source": "gemini_api",
                            "interpretation_fallback_used": "non",
                            "interpretation_error": str(exc),
                        }
                        if disable_interpretation_fallback:
                            st.error("Erreur d'interprétation Gemini : " + str(exc))
                            interpretation_data = None
                        else:
                            interpretation_data = {
                                "interpretation": basic_interpretation,
                                "key_findings": [],
                                "business_comment": "Interprétation locale utilisée après échec de Gemini.",
                                "limitations": "Interprétation basée uniquement sur le résultat local plutôt que sur Gemini.",
                                "confidence": 0.0,
                            }

                if interpretation_data:
                    st.markdown(interpretation_data["interpretation"])
                    if interpretation_data.get("key_findings"):
                        st.markdown("**Points clés :**")
                        for point in interpretation_data["key_findings"]:
                            st.markdown(f"- {point}")
                    if interpretation_data.get("business_comment"):
                        st.markdown("**Commentaire métier :**")
                        st.write(interpretation_data["business_comment"])
                    if interpretation_data.get("limitations"):
                        st.markdown("**Limitations :**")
                        st.write(interpretation_data["limitations"])
                else:
                    st.info("Aucune interprétation disponible.")

                st.markdown("### Métadonnées d'interprétation")
                st.write(
                    {
                        "interpretation_source": interpretation_meta.get("interpretation_source"),
                        "interpretation_fallback_used": interpretation_meta.get("interpretation_fallback_used"),
                        "interpretation_error": interpretation_meta.get("interpretation_error"),
                        "gemini_model": os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite"),
                        "disable_llm_interpretation_fallback": "oui"
                        if os.getenv("DISABLE_LLM_INTERPRETATION_FALLBACK", "false").lower().strip() == "true"
                        else "non",
                    }
                )

                st.markdown("## Visualisation")
                numeric_cols = df.select_dtypes(include="number").columns.tolist()
                text_cols = df.select_dtypes(exclude="number").columns.tolist()

                if len(numeric_cols) > 0 and len(text_cols) > 0:
                    fig = px.bar(
                        df,
                        x=text_cols[0],
                        y=numeric_cols[-1],
                        title="Visualisation automatique",
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Aucune visualisation automatique disponible pour ce résultat.")
            except Exception as e:
                st.error("Erreur pendant l'exécution de la requête.")
                st.exception(e)
