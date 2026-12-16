"""Figures du rapport et des diapositives.

Les figures d'exploration sont reprises telles quelles du carnet final.
Les poids de la logistique viennent du Pipeline sauvegardé.
Les résultats du test recopient la cellule « Évaluation finale sur le test » du carnet.

Lancement depuis la racine du dépôt : python rapport/figures.py
"""
import base64
import json
from pathlib import Path

import __main__
import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "rapport" / "figures"
CRISE, AUTRE, NEUTRE = "#b22222", "#2a6fdb", "#c8c8c8"


def log_signe(x):
    return np.sign(x) * np.log1p(np.abs(x))


# le Pipeline a été enregistré depuis un carnet : il cherche log_signe dans __main__
__main__.log_signe = log_signe


def figures_du_carnet():
    carnet = json.loads((RACINE / "livrables" / "sujet7_carnet.ipynb").read_text(encoding="utf-8"))
    images = [o["data"]["image/png"] for c in carnet["cells"] if c["cell_type"] == "code"
              for o in c.get("outputs", []) if "image/png" in o.get("data", {})]
    noms = ["decennies", "calendrier", "asymetrie", "indicateurs", "variations"]
    assert len(images) == len(noms), "le carnet n'a plus le même nombre de figures"
    for nom, image in zip(noms, images):
        (SORTIE / f"{nom}.png").write_bytes(base64.b64decode(image))


NOMS = {
    "banking_crisis_lag1": "crise l'année d'avant",
    "banking_crisis": "crise cette année",
    "independence": "pays indépendant",
    "sovereign_external_debt_default": "défaut dette extérieure",
    "var_exch_usd": "variation du change",
    "currency_crises_lag1": "crise de change l'année d'avant",
    "currency_crises": "crise de change",
    "inflation_crises_lag1": "crise d'inflation l'année d'avant",
    "inflation_crises": "crise d'inflation",
    "exch_usd_lag2": "change il y a 2 ans",
    "inflation_annual_cpi_lag1": "inflation l'année d'avant",
    "inflation_annual_cpi": "inflation",
    "gdp_weighted_default": "défaut pondéré par le PIB",
}


def libelle(nom):
    nom = nom.split("__", 1)[1]
    if nom.startswith("country_"):
        return "pays : " + nom[len("country_"):]
    return NOMS.get(nom, nom)


def poids_logistique():
    # fichier du groupe, versionné dans le dépôt : ne jamais charger un joblib d'une source inconnue
    pipeline = joblib.load(RACINE / "livrables" / "pipeline_logistique.joblib")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, horizon, titre in zip(axes, (0, 1), ("Crise l'année même", "Crise l'année suivante")):
        modele = pipeline["modeles"][horizon]
        noms = modele[:-1].get_feature_names_out()
        poids = modele[-1].coef_[0]
        haut = np.argsort(-np.abs(poids))[:12][::-1]
        couleurs = [CRISE if poids[i] > 0 else AUTRE for i in haut]
        ax.barh([libelle(noms[i]) for i in haut], poids[haut], color=couleurs, height=0.6)
        ax.axvline(0, color="#555555", linewidth=0.8)
        ax.set_title(titre)
        ax.set_xlabel("poids (vers la crise à droite)")
        ax.grid(axis="x", color="#e5e5e5")
        ax.set_axisbelow(True)
        for cote in ("top", "right"):
            ax.spines[cote].set_visible(False)
    fig.suptitle("Les 12 plus gros poids de la logistique retenue", fontsize=12)
    fig.tight_layout()
    fig.savefig(SORTIE / "poids_logistique.png", dpi=160)
    plt.close(fig)


# cellule « Évaluation finale sur le test » du carnet : 258 lignes, 40 crises, 218 années calmes
TEST = {
    "logistique réglée": {"détectées": (35, 36), "fausses alertes": (110, 136)},
    "règle « comme l'an dernier »": {"détectées": (35, 35), "fausses alertes": (10, 10)},
    "Isolation Forest": {"détectées": (24, 33), "fausses alertes": (37, 91)},
}


def resultats_test():
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
    modeles = list(TEST)
    y = np.arange(len(modeles))
    for ax, horizon, titre in zip(axes, (0, 1), ("Crise l'année même", "Crise l'année suivante")):
        detectees = [TEST[m]["détectées"][horizon] for m in modeles]
        fausses = [TEST[m]["fausses alertes"][horizon] for m in modeles]
        ax.barh(y + 0.18, detectees, height=0.34, color=CRISE, label="crises détectées (sur 40)")
        ax.barh(y - 0.18, fausses, height=0.34, color=NEUTRE, label="fausses alertes (sur 218)")
        for i in range(len(modeles)):
            ax.text(detectees[i] + 2, y[i] + 0.18, str(detectees[i]), va="center", fontsize=9)
            ax.text(fausses[i] + 2, y[i] - 0.18, str(fausses[i]), va="center", fontsize=9)
        ax.set_yticks(y, modeles)
        ax.set_xlim(0, 160)
        ax.set_title(titre)
        ax.grid(axis="x", color="#e5e5e5")
        ax.set_axisbelow(True)
        for cote in ("top", "right"):
            ax.spines[cote].set_visible(False)
    axes[0].invert_yaxis()  # axe partagé : une seule inversion
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Test 1995-2014 : 40 crises, 218 années sans crise", fontsize=12)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(SORTIE / "resultats_test.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    SORTIE.mkdir(exist_ok=True)
    figures_du_carnet()
    poids_logistique()
    resultats_test()
    print("figures écrites dans", SORTIE)
