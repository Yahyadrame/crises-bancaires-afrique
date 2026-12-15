# Anticiper les crises bancaires en Afrique

Projet de fin de module Apprentissage automatique, Master 2 Informatique, Université Assane Seck de Ziguinchor, 2025-2026. Sujet 7.

## Équipe

| Membre | Rôle |
|---|---|
| Yaya Drame (@Yahyadrame) | Modélisation |
| Maniang (@maniangdieng) | Données, rapport et diapositives |
| Awa Yombe Mane (@ashura-mane) | Évaluation |

## Objectif et résultats

Prédire une crise bancaire l'année suivante dans les pays africains, avec un découpage par pays (GroupKFold) et un test gardé pour la fin.

- Modèle retenu : régression logistique réglée, seuil choisi par F1 sous rappel ≥ 0,80 (validation croisée).
- Sur le test : rappel 0,875 / 0,90, mais beaucoup de fausses alertes (110 sur 136).
- La règle « dernière crise connue » est plus précise (F1 0,82, 10 fausses alertes) mais ne détecte aucun début de crise.
- Choix détaillés : [protocole](docs/protocole.md), [décisions](docs/decisions.md).

## Livrables

- [Carnet](livrables/sujet7_carnet.ipynb) et [Pipeline sauvegardé](livrables/pipeline_logistique.joblib)
- [Rapport](livrables/sujet7_rapport.pdf)
- [Diapositives](livrables/sujet7_diapositives.pdf)
- [Application Streamlit](https://yahyadrame-crises-bancaires-afrique-appapp-bonus27-strea-0v1nv4.streamlit.app/) (bonus : probabilité de crise par pays et année)

[![Ouvrir dans Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Yahyadrame/crises-bancaires-afrique/blob/main/livrables/sujet7_carnet.ipynb)

## Exécuter le carnet

Ouvrir dans Colab puis « Exécution > Redémarrer la session et tout exécuter ». Les données se téléchargent toutes seules.

## Plan du dépôt

- `livrables/` : versions remises
- `notebooks/` : carnets de travail
- `data/raw/` : CSV de secours
- `docs/` : décisions, fiche de cadrage, journal
- `rapport/`, `slides/`, `app/` : sources
