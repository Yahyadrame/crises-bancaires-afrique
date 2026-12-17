# Anticiper les crises bancaires en Afrique

Projet de fin de module Apprentissage automatique, Master 2 Informatique, Université Assane Seck de Ziguinchor, 2025-2026. Sujet 7.

## Équipe

| Membre | Rôle |
|---|---|
| Yaya Drame (@Yahyadrame) | Modélisation |
| Maniang Dieng (@maniangdieng) | Données, rapport et diapositives |
| Awa Yombe Mane (@ashura-mane) | Évaluation |

## Objectif et résultats

Prédire, à partir des indicateurs d'un pays, s'il y a une crise bancaire l'année même puis l'année suivante (13 pays africains, 1860-2014). Découpage dans le temps : apprentissage sur les années prédites avant 1995, validation croisée sur 1980-84, 1985-89 et 1990-94, test à partir de 1995 utilisé une seule fois. Un test complémentaire retire un pays à la fois (GroupKFold).

- Modèle retenu : régression logistique réglée, seuil choisi sur la validation (meilleur F1 avec un rappel d'au moins 0,80).
- Sur le test (258 lignes, 40 crises) : rappel 0,875 (année même) et 0,90 (année suivante), mais 110 et 136 fausses alertes sur 218 années sans crise.
- La règle « comme l'année dernière » fait mieux (F1 0,82, 10 fausses alertes). Aucune des deux ne prévoit vraiment les débuts de crise : 5 dans le test, la logistique en trouve 0 puis 1.
- Choix détaillés : [protocole](docs/protocole.md), [décisions](docs/decisions.md).

## Livrables

- [Carnet](livrables/sujet7_carnet.ipynb) et [Pipeline sauvegardé](livrables/pipeline_logistique.joblib)
- [Rapport](livrables/sujet7_rapport.pdf) et diapositives animées : [PowerPoint](livrables/sujet7_diapositives.pptx), [PDF](livrables/sujet7_diapositives.pdf) (sources dans `rapport/` et `slides/`)
- [Application Streamlit](https://crises-bancaires-afrique.streamlit.app/) (bonus : probabilité de crise par pays et année)

[![Ouvrir dans Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Yahyadrame/crises-bancaires-afrique/blob/main/livrables/sujet7_carnet.ipynb)

## Exécuter le carnet

Ouvrir dans Colab puis « Exécution > Redémarrer la session et tout exécuter ». Les données se téléchargent toutes seules.

## Recharger le Pipeline

Le fichier a été enregistré avec scikit-learn 1.10. Avant `joblib.load`, définir `log_signe(x) = np.sign(x) * np.log1p(np.abs(x))` dans `__main__` (voir `app/app.py`).

## Plan du dépôt

- `livrables/` : versions remises
- `notebooks/` : carnets de travail
- `data/raw/` : CSV de secours
- `docs/` : décisions, fiche de cadrage, journal
- `rapport/`, `slides/`, `app/` : sources
