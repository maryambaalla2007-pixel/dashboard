import streamlit as st
import pandas as pd
import plotly.express as px

# Configuration
st.set_page_config(
    page_title="Data Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)

# Titre
st.title("📊 Data Analysis Dashboard")

st.write("Bienvenue dans notre application d'analyse des données.")

# Sidebar
st.sidebar.title("Menu")
st.sidebar.write("Analyse des données")

# Importation du fichier
file = st.sidebar.file_uploader(
    "Importer votre fichier Excel",
    type=["xlsx"]
)

if file is not None:

    df = pd.read_excel(file)

    st.success("Fichier importé avec succès !")

    st.subheader("Aperçu des données")
    st.dataframe(df.head())

    st.subheader("Informations générales")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Nombre de lignes", df.shape[0])

    with col2:
        st.metric("Nombre de colonnes", df.shape[1])

    with col3:
        st.metric("Valeurs manquantes", df.isnull().sum().sum())

else:
    st.info("Veuillez importer votre fichier Excel.")

    