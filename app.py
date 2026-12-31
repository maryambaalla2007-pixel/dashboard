import pandas as pd
import plotly.express as px
import streamlit as st

from nettoyage import nettoyer

st.set_page_config(page_title="Analyse de données", page_icon="📊", layout="wide")


@st.cache_data
def charger(fichier):
    if fichier.name.lower().endswith(".xlsx"):
        return pd.read_excel(fichier)
    try:
        return pd.read_csv(fichier, sep=None, engine="python")  # détecte , ou ;
    except UnicodeDecodeError:
        fichier.seek(0)
        return pd.read_csv(fichier, sep=None, engine="python", encoding="latin-1")


st.title("📊 Analyse de données")
fichier = st.sidebar.file_uploader("Importer un fichier", type=["csv", "xlsx"])

if fichier is None:
    st.info("Importez un fichier CSV ou Excel depuis la barre latérale.")
    st.stop()

try:
    df = charger(fichier)
except Exception as e:
    st.error(f"Impossible de lire le fichier : {e}")
    st.stop()

df = nettoyer(df)

if df.empty:
    st.warning("Aucune ligne après le nettoyage.")
    st.stop()

# Filtres
st.sidebar.header("Filtres")
for col in df.select_dtypes(exclude="number").columns:
    if df[col].nunique() <= 30:
        choix = st.sidebar.multiselect(str(col), df[col].dropna().unique())
        if choix:
            df = df[df[col].isin(choix)]

if df.empty:
    st.warning("Aucune ligne ne correspond aux filtres.")
    st.stop()

nums = df.select_dtypes(include="number").drop(columns="ID", errors="ignore").columns.tolist()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Lignes", len(df))
c2.metric("Colonnes", df.shape[1])
c3.metric("Valeurs manquantes", int(df.isna().sum().sum()))
c4.metric("Doublons", int(df.drop(columns="ID", errors="ignore").duplicated().sum()))

apercu, stats, graphes, correl = st.tabs(
    ["Aperçu", "Statistiques", "Graphiques", "Corrélations"]
)

with apercu:
    st.dataframe(df)
    st.download_button(
        "Télécharger les données nettoyées",
        df.to_csv(index=False).encode("utf-8-sig"),
        "donnees_nettoyees.csv",
        "text/csv",
    )

with stats:
    st.subheader("Résumé")
    st.dataframe(df.describe(include="all").T.astype(str))
    st.subheader("Valeurs manquantes par colonne")
    st.dataframe(df.isna().sum().rename("Manquantes"))

with graphes:
    type_g = st.selectbox("Type", ["Barres", "Histogramme", "Nuage de points", "Courbe", "Boîte"])
    x = st.selectbox("Axe X", df.columns)

    if type_g == "Histogramme":
        st.plotly_chart(px.histogram(df, x=x))
    elif not nums:
        st.warning("Ce graphique nécessite une colonne numérique.")
    else:
        y = st.selectbox("Axe Y", nums)
        if type_g == "Barres":
            calculs = {"Somme": "sum", "Moyenne": "mean", "Nombre": "count"}
            calcul = st.radio("Calcul", list(calculs), horizontal=True)
            donnees = df.groupby(x)[y].agg(calculs[calcul]).reset_index(name=calcul)
            st.plotly_chart(px.bar(donnees, x=x, y=calcul))
        elif type_g == "Nuage de points":
            st.plotly_chart(px.scatter(df, x=x, y=y))
        elif type_g == "Courbe":
            st.plotly_chart(px.line(df.sort_values(x), x=x, y=y))
        else:
            st.plotly_chart(px.box(df, x=x, y=y))

with correl:
    if len(nums) < 2:
        st.info("Il faut au moins deux colonnes numériques.")
    else:
        fig = px.imshow(
            df[nums].corr(), text_auto=".2f", zmin=-1, zmax=1,
            color_continuous_scale="RdBu_r",
        )
        st.plotly_chart(fig)
