import pandas as pd


def _format_number(value) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)

    sign = "-" if number < 0 else ""
    number = abs(number)
    formatted = f"{number:,.2f}"
    integer, fraction = formatted.split(".")
    integer = integer.replace(",", " ")
    return f"{sign}{integer},{fraction}"


def _choose_main_numeric_column(dataframe: pd.DataFrame) -> str:
    numeric_cols = dataframe.select_dtypes(include="number").columns.tolist()
    if not numeric_cols:
        return ""

    totals = {}
    for col in numeric_cols:
        try:
            totals[col] = dataframe[col].abs().sum(skipna=True)
        except Exception:
            totals[col] = 0

    if totals:
        return max(totals, key=totals.get)

    return numeric_cols[0]


def interpret_result(question: str, dataframe) -> str:
    if dataframe is None or dataframe.empty:
        return (
            "La requête n’a retourné aucun résultat. "
            "Il est possible que les critères utilisés ne correspondent à aucune donnée disponible."
        )

    nb_rows = len(dataframe)
    nb_cols = len(dataframe.columns)
    numeric_cols = dataframe.select_dtypes(include="number").columns.tolist()
    text_cols = dataframe.select_dtypes(exclude="number").columns.tolist()

    if numeric_cols and text_cols:
        main_numeric = _choose_main_numeric_column(dataframe)
        main_text = text_cols[0]

        total = dataframe[main_numeric].sum(skipna=True)
        average = dataframe[main_numeric].mean(skipna=True)
        maximum = dataframe[main_numeric].max(skipna=True)
        minimum = dataframe[main_numeric].min(skipna=True)

        max_row = dataframe.loc[dataframe[main_numeric].idxmax()] if not dataframe[main_numeric].isna().all() else None
        max_item = None
        if max_row is not None:
            max_item = max_row.get(main_text)

        parts = [f"Le résultat contient {nb_rows} ligne(s).", f"L’indicateur principal analysé est {main_numeric}."]
        if max_item is not None:
            parts.append(
                f"La valeur la plus élevée est observée pour {max_item}, avec { _format_number(maximum)}."
            )
        else:
            parts.append(f"La valeur la plus élevée est de { _format_number(maximum)}.")
        parts.append(f"La moyenne observée est de {_format_number(average)}.")
        parts.append(
            f"Cela indique que {max_item if max_item is not None else 'ce résultat'} domine cet indicateur dans les résultats retournés."
        )
        return " ".join(parts)

    if numeric_cols:
        main_numeric = _choose_main_numeric_column(dataframe)
        total = dataframe[main_numeric].sum(skipna=True)
        average = dataframe[main_numeric].mean(skipna=True)
        maximum = dataframe[main_numeric].max(skipna=True)
        minimum = dataframe[main_numeric].min(skipna=True)

        return (
            f"Le résultat présente {nb_rows} ligne(s) et {nb_cols} colonne(s). "
            f"La colonne {main_numeric} totalise {_format_number(total)}, "
            f"avec une moyenne de {_format_number(average)}, un minimum de {_format_number(minimum)} "
            f"et un maximum de {_format_number(maximum)}."
        )

    if text_cols:
        main_text = text_cols[0]
        distinct_count = dataframe[main_text].nunique(dropna=True)
        columns_list = ", ".join(text_cols)
        return (
            f"Le résultat contient {distinct_count} éléments distincts. "
            f"Les principales colonnes retournées sont : {columns_list}."
        )

    return (
        f"Le résultat contient {nb_rows} ligne(s) et {nb_cols} colonne(s). "
        "Les résultats sont présents, mais aucune colonne exploitable n’a été détectée."
    )
