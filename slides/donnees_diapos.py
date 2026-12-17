"""Données des graphiques natifs des diapositives PowerPoint.

Écrit slides/donnees_diapos.json, lu par slides/construire_pptx.js :
- le nombre de pays en crise bancaire chaque année (données brutes) ;
- les poids les plus forts de la logistique retenue (Pipeline sauvegardé).

Lancement depuis la racine du dépôt : python slides/donnees_diapos.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "rapport"))
import figures  # noqa: E402  (définit log_signe dans __main__ pour charger le Pipeline)
import joblib  # noqa: E402

donnees = pd.read_csv(RACINE / "data" / "raw" / "african_crises.csv")
crises = (donnees.assign(crise=donnees["banking_crisis"].eq("crisis"))
          .groupby("year")["crise"].sum().reindex(range(1860, 2015), fill_value=0))

# fichier du groupe, versionné dans le dépôt : ne jamais charger un joblib d'une source inconnue
pipeline = joblib.load(RACINE / "livrables" / "pipeline_logistique.joblib")
poids = {}
for horizon in (0, 1):
    modele = pipeline["modeles"][horizon]
    noms = modele[:-1].get_feature_names_out()
    coef = modele[-1].coef_[0]
    haut = np.argsort(-np.abs(coef))[:8]
    poids[horizon] = [{"nom": figures.libelle(noms[i]), "poids": round(float(coef[i]), 3)} for i in haut]

sortie = {
    "annees": [int(a) for a in crises.index],
    "pays_en_crise": [int(v) for v in crises.values],
    "poids_annee_meme": poids[0],
    "poids_annee_suivante": poids[1],
}
(RACINE / "slides" / "donnees_diapos.json").write_text(
    json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
print("écrit : slides/donnees_diapos.json")
