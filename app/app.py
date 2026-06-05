import streamlit as st
import plotly.express as px

from src.sql_generator import generate_sql_from_question
from src.sql_validator import validate_sql, add_limit_if_missing
from src.query_executor import execute_query
from src.result_interpreter import interpret_result

st.set_page_config(page_title="Agent Data Analyst", layout="wide")

st.title("Prototype d'agent intelligent d'aide a l'analyse decisionnelle")
st.write("Pose une question en langage naturel sur la base de donnees de ventes.")

question = st.text_input("Question", placeholder="Ex. Quels sont les 5 produits les plus vendus ?")

if st.button("Analyser"):
    if not question.strip():
        st.warning("Entre une question avant de lancer l'analyse.")
    else:
        sql = generate_sql_from_question(question)
        is_valid, validation_message = validate_sql(sql)

        st.subheader("1. Requete SQL generee")
        st.code(sql, language="sql")

        st.subheader("2. Validation")
        if not is_valid:
            st.error(validation_message)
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
                    st.info("Aucune visualisation automatique disponible pour ce resultat.")

            except Exception as e:
                st.error("Erreur pendant l'execution de la requete.")
                st.exception(e)
