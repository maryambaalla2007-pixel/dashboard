import pandas as pd
import streamlit as st


def nettoyer(df):
    # Nettoyage
    st.sidebar.header("Nettoyage")
    avant = df.copy()

    if st.sidebar.checkbox("Nettoyer les textes (espaces, majuscules)"):
        for col in df.select_dtypes(exclude=["number", "datetime", "bool"]).columns:
            df[col] = df[col].map(lambda v: (v.strip().title() or None) if isinstance(v, str) else v)

    if st.sidebar.checkbox("Supprimer les lignes et colonnes vides"):
        df = df.dropna(axis=1, how="all")
        df = df.dropna(how="all", subset=[c for c in df.columns if c != "ID"] or None)

    if st.sidebar.checkbox("Supprimer les doublons"):
        df = df.drop_duplicates(subset=[c for c in df.columns if c != "ID"] or None)

    methode = st.sidebar.selectbox(
        "Valeurs manquantes",
        ["Ne rien faire", "Supprimer les lignes", "Remplir (moyenne)", "Remplir (médiane)"],
    )
    if methode == "Supprimer les lignes":
        df = df.dropna()
    elif methode != "Ne rien faire":
        for col in df.columns.drop("ID", errors="ignore"):
            if not df[col].isna().any() or df[col].isna().all():
                continue
            if pd.api.types.is_numeric_dtype(df[col]):
                valeur = df[col].mean() if "moyenne" in methode else df[col].median()
            else:
                valeur = df[col].mode()[0]  # texte : valeur la plus fréquente
            df[col] = df[col].fillna(valeur)

    st.sidebar.caption(f"Lignes supprimées : {len(avant) - len(df)}")
    return df
