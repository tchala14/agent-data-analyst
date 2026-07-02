import streamlit as st
import plotly.express as px

from src.sql_generator import generate_sql_from_question
from src.sql_validator import validate_sql, add_limit_if_missing
from src.query_executor import execute_query
from src.result_interpreter import interpret_result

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

st.set_page_config(page_title="Agent Data Analyst", layout="wide")

st.sidebar.title("Agent Data Analyst")
st.sidebar.markdown("### Questions analytiques prédéfinies")
question_options = [item["label"] for item in PREDEFINED_QUESTIONS]
selected_question = st.sidebar.selectbox("Choisir une question", question_options)

if st.sidebar.button("Charger cette question"):
    st.session_state.question_input = selected_question

if "question_history" not in st.session_state:
    st.session_state.question_history = []

st.sidebar.markdown("---")
st.sidebar.subheader("Historique de la session")
if st.session_state.question_history:
    for previous in reversed(st.session_state.question_history[-10:]):
        st.sidebar.write(f"- {previous}")
else:
    st.sidebar.write("Aucune question posée pour l'instant.")

st.title("Prototype d'agent intelligent d'aide a l'analyse decisionnelle")
st.write("Pose une question en langage naturel sur la base de données de ventes.")

question = st.text_input("Question", placeholder="Ex. Quels sont les 5 produits les plus vendus ?", key="question_input")

if st.button("Analyser"):
    if not question.strip():
        st.warning("Entre une question avant de lancer l'analyse.")
    else:
        if not st.session_state.question_history or st.session_state.question_history[-1] != question:
            st.session_state.question_history.append(question)

        sql = generate_sql_from_question(question)
        if sql is None:
            st.error(
                "Question non comprise. Essayez une question sur les ventes, les produits, les clients ou les pays."
            )
            st.info(
                "Exemples : 'Quels sont les 5 produits les plus vendus ?', 'Quel est le chiffre d'affaires par mois ?'."
            )
        else:
            is_valid, validation_message = validate_sql(sql)

            st.subheader("1. Requete SQL generee")
            st.code(sql, language="sql")

            st.subheader("2. Validation")
            if not is_valid:
                st.error(validation_message)
                st.info("Vérifiez que la requête est une seule instruction SELECT sans mots-clés dangereux.")
            else:
                st.success(validation_message)
                safe_sql = add_limit_if_missing(sql)

                try:
                    df = execute_query(safe_sql)

                    st.subheader("3. Resultats")
                    st.dataframe(df, use_container_width=True)

                    st.subheader("4. Interpretation analytique")
                    st.write(interpret_result(question, df))

                    st.subheader("5. Visualisation simple")
                    numeric_cols = df.select_dtypes(include="number").columns.tolist()
                    text_cols = df.select_dtypes(exclude="number").columns.tolist()

                    if len(numeric_cols) > 0 and len(text_cols) > 0:
                        fig = px.bar(df, x=text_cols[0], y=numeric_cols[-1], title="Visualisation automatique")
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("Aucune visualisation automatique disponible pour ce résultat.")

                except Exception as e:
                    st.error("Erreur pendant l'exécution de la requête.")
                    st.exception(e)
