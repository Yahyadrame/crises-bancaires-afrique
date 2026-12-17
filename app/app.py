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


st.set_page_config(page_title="Crises bancaires en Afrique", page_icon="📉", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 1.5rem; max-width: 1180px;}
header[data-testid="stHeader"] {background: transparent;}
.hero {background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 60%, #38BDF8 100%); color: #fff;
       border-radius: 20px; padding: 2rem 2.2rem; margin-bottom: 1.2rem; box-shadow: 0 10px 30px rgba(37,99,235,.25);}
.hero h1 {color: #fff; font-size: 2.2rem; font-weight: 800; margin: 0 0 .4rem; padding: 0; letter-spacing: -.02em;}
.hero p {color: rgba(255,255,255,.9); margin: 0; font-size: 1.02rem; max-width: 820px;}
.kpis {display: grid; grid-template-columns: repeat(4, 1fr); gap: .9rem; margin-bottom: 1.2rem;}
.kpi {background: #fff; border-radius: 16px; padding: 1rem 1.2rem; box-shadow: 0 2px 12px rgba(30,41,59,.07);}
.kpi .v {font-size: 1.7rem; font-weight: 800; color: #1E3A8A;}
.kpi .t {font-size: .78rem; text-transform: uppercase; letter-spacing: .07em; color: #64748B;}
.kpi .d {font-size: .82rem; color: #64748B; margin-top: .15rem;}
[data-testid="stVerticalBlockBorderWrapper"] {background: #fff; border: none !important; border-radius: 18px;
       box-shadow: 0 2px 14px rgba(30,41,59,.08); padding: .6rem .8rem;}
h3 {font-weight: 700; color: #1E3A8A; font-size: 1.15rem !important;}
.carte {background: #fff; border-radius: 20px; padding: 1.5rem 1.7rem; box-shadow: 0 10px 28px rgba(30,41,59,.14);}
.etiquette {font-size: .8rem; text-transform: uppercase; letter-spacing: .09em; color: #64748B;}
.proba {font-size: 4.4rem; font-weight: 800; line-height: 1.05; margin: .2rem 0;}
.jauge {position: relative; height: 14px; background: #E2E8F0; border-radius: 10px; margin: 1rem 0 .5rem;}
.rempli {height: 100%; border-radius: 10px;}
.marque {position: absolute; top: -6px; width: 3px; height: 26px; background: #0F172A; border-radius: 2px;}
.seuil {font-size: .85rem; color: #64748B;}
.verdict {display: inline-block; font-weight: 700; margin-top: 1rem; padding: .5rem .9rem; border-radius: 10px;}
.note {font-size: .9rem; color: #475569; margin-top: 1rem; padding: .7rem 1rem; background: #E8EEF9; border-radius: 12px;}
.avert {font-size: .85rem; color: #64748B; margin-top: 1rem;}
@media (max-width: 800px) {.kpis {grid-template-columns: repeat(2, 1fr);} .hero h1 {font-size: 1.6rem;}}
</style>
""", unsafe_allow_html=True)

pipeline = charger_pipeline()
df = charger_donnees()

st.markdown("""
<div class="hero"><h1>📉 Anticiper les crises bancaires en Afrique</h1>
<p>Une régression logistique estime si un pays est en crise bancaire une année donnée, ou le sera l'année suivante.
Seuil d'alerte : meilleur F1 avec un rappel d'au moins 0,80.</p></div>
<div class="kpis">
<div class="kpi"><div class="t">Rappel (test)</div><div class="v">0,875 · 0,90</div><div class="d">année même · année suivante</div></div>
<div class="kpi"><div class="t">AUC</div><div class="v">0,85 · 0,84</div><div class="d">test 1995-2014, 40 crises</div></div>
<div class="kpi"><div class="t">Fausses alertes</div><div class="v">110 · 136</div><div class="d">sur 218 années sans crise</div></div>
<div class="kpi"><div class="t">Débuts de crise vus</div><div class="v">0 · 1 sur 5</div><div class="d">la règle « comme l'an dernier » : 35 crises, 10 fausses alertes</div></div>
</div>
""", unsafe_allow_html=True)

gauche, droite = st.columns([3, 2], gap="large")

with gauche:
    with st.container(border=True):
        st.subheader("1 · Choisir un cas")
        c1, c2 = st.columns(2)
        pays = c1.selectbox("Pays", sorted(df["country"].unique()))
        annees = df.loc[df["country"] == pays, "year"]
        horizon = c2.radio("Prédire la crise", [0, 1], horizontal=True,
                           format_func=lambda h: "de cette année" if h == 0 else "de l'année suivante")
        annee = st.select_slider("Année d'observation", options=sorted(annees), value=int(annees.max()))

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

    with st.container(border=True):
        st.subheader("2 · Indicateurs de l'année")
        st.caption("Remplis avec les données du pays, modifiables. Les années précédentes restent celles des données.")
        modifie = False
        for col, nom in NOMBRES.items():
            avant = None if pd.isna(depart[col]) else float(depart[col])
            bas, haut = float(df[col].min()), float(df[col].max())  # bornes observées dans les données
            saisi = st.number_input(f"{nom}, de {bas:.4g} à {haut:.4g}", bas, haut, avant,
                                    format="%.4f", key=f"{col}-{pays}-{annee}")
            modifie |= saisi != avant
            ligne[col] = np.nan if saisi is None else saisi
        grille = st.columns(2)
        for i, (col, nom) in enumerate(OUI_NON.items()):
            avant = int(depart[col])
            saisi = grille[i % 2].selectbox(nom, [0, 1], avant, format_func=lambda v: "oui" if v else "non",
                                            key=f"{col}-{pays}-{annee}")
            modifie |= saisi != avant
            ligne[col] = saisi
    for col in ["exch_usd", "inflation_annual_cpi"]:
        ligne["var_" + col] = log_signe(ligne[col]) - log_signe(ligne[col + "_lag1"])

x = ligne[pipeline["variables"][horizon]]
proba = float(pipeline["modeles"][horizon].predict_proba(x)[0, 1])
seuil = pipeline["seuils"][horizon]

with droite:
    alerte = proba >= seuil
    couleur = "#DC2626" if alerte else "#16A34A"
    fond = "#FEE2E2" if alerte else "#DCFCE7"
    verdict = ("⚠️ Alerte : crise probable, la probabilité atteint le seuil." if alerte
               else "✅ Pas d'alerte : la probabilité est sous le seuil.")
    if modifie:
        note = "Valeurs modifiées : c'est une simulation, sans observation à comparer."
    else:
        obs = depart["banking_crisis" if horizon == 0 else "crise_suivante"]
        note = ("Crise réellement observée" + ("" if horizon == 0 else " l'année suivante") + " : "
                + ("inconnue" if pd.isna(obs) else "oui" if obs else "non"))
    st.markdown(f"""<div class="carte" style="border-top: 6px solid {couleur}">
<div class="etiquette">Probabilité de crise · {pays} {annee}</div>
<div class="proba" style="color: {couleur}">{proba:.0%}</div>
<div class="jauge"><div class="rempli" style="width: {proba * 100:.0f}%; background: {couleur}"></div>
<div class="marque" style="left: {seuil * 100:.0f}%"></div></div>
<div class="seuil">Trait noir : seuil d'alerte à {seuil:.0%}</div>
<div class="verdict" style="color: {couleur}; background: {fond}">{verdict}</div>
<div class="note">{note}</div>
<div class="avert">Outil pédagogique, à ne pas utiliser seul pour décider. Les années avant 1995 ont servi à
l'apprentissage : leurs probabilités sont trop optimistes.</div></div>""", unsafe_allow_html=True)
