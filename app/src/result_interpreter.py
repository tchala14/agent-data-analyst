def interpret_result(question: str, dataframe) -> str:
    if dataframe.empty:
        return "La requete n'a retourne aucun resultat."

    nb_rows = len(dataframe)
    nb_cols = len(dataframe.columns)

    message = f"La requete a retourne {nb_rows} ligne(s) et {nb_cols} colonne(s). "

    numeric_cols = dataframe.select_dtypes(include="number").columns
    if len(numeric_cols) > 0:
        col = numeric_cols[-1]
        max_value = dataframe[col].max()
        message += f"La valeur maximale observee dans la colonne '{col}' est {max_value}."
    else:
        message += "Les resultats peuvent etre lus directement dans le tableau."

    return message
