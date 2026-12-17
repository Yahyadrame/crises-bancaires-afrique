"""Application Streamlit : probabilité de crise bancaire à partir du Pipeline sauvegardé."""
import __main__
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

DOSSIER = Path(__file__).resolve().parent  # l'archive remise se lance seule


def log_signe(x):
    return np.sign(x) * np.log1p(np.abs(x))


# le fichier joblib a été enregistré depuis un carnet : il cherche log_signe dans __main__
__main__.log_signe = log_signe


@st.cache_resource
def charger_pipeline():
    return joblib.load(DOSSIER / "pipeline_logistique.joblib")


@st.cache_data
def charger_donnees():
    df = pd.read_csv(DOSSIER / "african_crises.csv")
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
st.write("Régression logistique qui estime si un pays est en crise bancaire une année donnée, ou le sera "
         "l'année suivante. Seuil d'alerte : meilleur F1 avec un rappel d'au moins 0,80.")
st.info("Sur le test (1995-2014, 40 crises), année même puis année suivante : rappel 0,875 et 0,90, "
        "110 et 136 fausses alertes sur 218 années sans crise, AUC 0,85 et 0,84. La règle « comme "
        "l'an dernier » détecte 35 crises avec 10 fausses alertes seulement. Le modèle ne voit presque "
        "aucun début de crise (0 puis 1 sur 5).")
st.caption("Outil pédagogique, à ne pas utiliser seul pour décider. Les années avant 1995 ont servi à "
           "l'apprentissage : leurs probabilités sont trop optimistes.")

pays = st.selectbox("Pays", sorted(df["country"].unique()))
annees = df.loc[df["country"] == pays, "year"]
annee = st.select_slider("Année d'observation", options=sorted(annees), value=int(annees.max()))
horizon = st.radio("Prédire la crise", [0, 1], format_func=lambda h: "de cette année" if h == 0 else "de l'année suivante")

ligne = df[(df["country"] == pays) & (df["year"] == annee)].copy()
depart = ligne.iloc[0]

NOMBRES = {"exch_usd": "Taux de change (monnaie locale pour 1 dollar)",
           "inflation_annual_cpi": "Inflation annuelle (%)",
           "gdp_weighted_default": "Dette en défaut rapportée au PIB"}
OUI_NON = {"domestic_debt_in_default": "Défaut sur la dette intérieure",
           "sovereign_external_debt_default": "Défaut sur la dette extérieure",
           "independence": "Pays indépendant",
           "currency_crises": "Crise de change",
           "inflation_crises": "Crise d'inflation"}
if horizon == 1:  # pour l'année même, c'est la cible
    OUI_NON["banking_crisis"] = "Crise bancaire cette année"

st.subheader("Indicateurs de l'année")
st.caption("Remplis avec les données du pays, modifiables. Les années précédentes restent celles des données.")
modifie = False
for col, nom in NOMBRES.items():
    avant = None if pd.isna(depart[col]) else float(depart[col])
    bas, haut = float(df[col].min()), float(df[col].max())  # bornes observées dans les données
    saisi = st.number_input(f"{nom}, de {bas:.4g} à {haut:.4g}", bas, haut, avant,
                            format="%.4f", key=f"{col}-{pays}-{annee}")
    modifie |= saisi != avant
    ligne[col] = np.nan if saisi is None else saisi
for col, nom in OUI_NON.items():
    avant = int(depart[col])
    saisi = st.selectbox(nom, [0, 1], avant, format_func=lambda v: "oui" if v else "non",
                         key=f"{col}-{pays}-{annee}")
    modifie |= saisi != avant
    ligne[col] = saisi
for col in ["exch_usd", "inflation_annual_cpi"]:
    ligne["var_" + col] = log_signe(ligne[col]) - log_signe(ligne[col + "_lag1"])

x = ligne[pipeline["variables"][horizon]]
proba = float(pipeline["modeles"][horizon].predict_proba(x)[0, 1])
seuil = pipeline["seuils"][horizon]

st.metric("Probabilité de crise", f"{proba:.0%}", f"seuil d'alerte : {seuil:.0%}", delta_color="off")
if proba >= seuil:
    st.error("Alerte : crise probable, la probabilité atteint le seuil.")
else:
    st.success("Pas d'alerte : la probabilité est sous le seuil.")
if modifie:
    st.write("Valeurs modifiées : c'est une simulation, sans observation à comparer.")
else:
    obs = depart["banking_crisis" if horizon == 0 else "crise_suivante"]
    st.write("Crise réellement observée" + ("" if horizon == 0 else " l'année suivante") + " :",
             "inconnue" if pd.isna(obs) else "oui" if obs else "non")
