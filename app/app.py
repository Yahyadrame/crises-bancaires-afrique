"""Application Streamlit : probabilité de crise bancaire à partir du Pipeline sauvegardé."""
import __main__
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

RACINE = Path(__file__).resolve().parent.parent


def log_signe(x):
    return np.sign(x) * np.log1p(np.abs(x))


# le fichier joblib a été enregistré depuis un carnet : il cherche log_signe dans __main__
__main__.log_signe = log_signe


@st.cache_resource
def charger_pipeline():
    return joblib.load(RACINE / "livrables" / "pipeline_logistique.joblib")


@st.cache_data
def charger_donnees():
    df = pd.read_csv(RACINE / "data" / "raw" / "african_crises.csv")
    df["banking_crisis"] = (df["banking_crisis"] == "crisis").astype(int)
    df["currency_crises"] = df["currency_crises"].clip(upper=1)  # comme le carnet : 2 -> 1
    df["exch_usd"] = df["exch_usd"].replace(0, np.nan)  # 0 = manquant (voir docs/protocole.md)

    def decaler(col, k):
        autre = df[["country", "year", col]].assign(year=df["year"] + k)
        return df[["country", "year"]].merge(autre, on=["country", "year"], how="left")[col].to_numpy()

    for col in ["exch_usd", "inflation_annual_cpi", "domestic_debt_in_default",
                "sovereign_external_debt_default", "currency_crises", "inflation_crises",
                "banking_crisis"]:
        df[col + "_lag1"] = decaler(col, 1)
    for col in ["exch_usd", "inflation_annual_cpi", "banking_crisis"]:
        df[col + "_lag2"] = decaler(col, 2)
    for col in ["exch_usd", "inflation_annual_cpi"]:
        df["var_" + col] = log_signe(df[col]) - log_signe(df[col + "_lag1"])
        df["var_" + col + "_lag1"] = log_signe(df[col + "_lag1"]) - log_signe(df[col + "_lag2"])
    df["crise_suivante"] = decaler("banking_crisis", -1)
    df["crises_3ans"] = df["banking_crisis_lag1"] + df["banking_crisis_lag2"] + decaler("banking_crisis", 3)
    return df


pipeline = charger_pipeline()
df = charger_donnees()

st.title("Anticiper les crises bancaires en Afrique")
st.caption("Régression logistique réglée, seuil choisi par F1 sous rappel ≥ 0,80. "
           "Outil pédagogique : beaucoup de fausses alertes. Les années avant 1995 ont servi à "
           "l'apprentissage : leurs probabilités sont trop optimistes, seules les années "
           "à partir de 1995 sont de vraies prévisions.")

pays = st.selectbox("Pays", sorted(df["country"].unique()))
annees = df.loc[df["country"] == pays, "year"]
annee = st.select_slider("Année d'observation", options=sorted(annees), value=int(annees.max()))
horizon = st.radio("Prédire la crise", [0, 1], format_func=lambda h: "de cette année" if h == 0 else "de l'année suivante")

ligne = df[(df["country"] == pays) & (df["year"] == annee)]
x = ligne[pipeline["variables"][horizon]]
proba = float(pipeline["modeles"][horizon].predict_proba(x)[0, 1])
seuil = pipeline["seuils"][horizon]

st.metric("Probabilité de crise", f"{proba:.0%}", f"seuil d'alerte : {seuil:.0%}", delta_color="off")
if proba >= seuil:
    st.error("Alerte : crise probable")
else:
    st.success("Pas d'alerte")
obs = ligne["banking_crisis" if horizon == 0 else "crise_suivante"].iloc[0]
st.write("Crise réellement observée" + ("" if horizon == 0 else " l'année suivante") + " :",
         "inconnue" if pd.isna(obs) else "oui" if obs else "non")
